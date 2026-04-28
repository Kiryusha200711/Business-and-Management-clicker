"""Finance system - Loans, credit, and financial management."""

from typing import Dict, List, Any, Optional
import uuid

from ..core.state import GameState
from ..core.models import Loan


class FinanceManager:
    """
    Manages financial operations:
    - Loans and credit
    - Bankruptcy detection
    - Financial reports
    - Tax calculations
    """
    
    def __init__(self, state: GameState, config: dict):
        self.state = state
        self.config = config
        
        # Loan terms
        self.base_interest_rate = 0.05  # 5% per tick (annualized in game terms)
        self.max_loan_ratio = 3.0  # Max loans = 3x assets
    
    def tick(self) -> Dict[str, Any]:
        """Process one finance tick."""
        summary = {
            "loan_payments": 0.0,
            "tax_paid": 0.0,
            "bankruptcy_risk": False,
            "loans_paid_off": [],
        }
        
        # Process loan payments
        payments = self._process_loan_payments()
        summary["loan_payments"] = payments
        
        # Check for paid-off loans
        paid_off = self._check_paid_loans()
        summary["loans_paid_off"] = paid_off
        
        # Calculate taxes (periodic)
        if self.state.run.ticks_played % 60 == 0:  # Every 60 ticks
            tax = self._calculate_and_pay_tax()
            summary["tax_paid"] = tax
        
        # Check bankruptcy risk
        summary["bankruptcy_risk"] = self._check_bankruptcy_risk()
        
        return summary
    
    def _process_loan_payments(self) -> float:
        """Process payments for all active loans."""
        total_payment = 0.0
        
        for loan_id, loan in list(self.state.run.loans.items()):
            payment = loan.make_payment()
            if payment > 0:
                self.state.run.cash -= payment
                total_payment += payment
        
        return total_payment
    
    def _check_paid_loans(self) -> List[str]:
        """Remove fully paid loans."""
        paid_off = []
        
        for loan_id, loan in list(self.state.run.loans.items()):
            if loan.remaining_ticks <= 0:
                paid_off.append(loan_id)
                self.state.run.remove_loan(loan_id)
        
        return paid_off
    
    def _calculate_and_pay_tax(self) -> float:
        """Calculate and pay corporate tax."""
        # Get effective tax rate
        base_rate = self.config.get("tax_rate", 0.15)
        
        # Apply lobbying reduction
        lobby_reduction = self.state.run.lobbying_level * self.config.get("lobby_tax_reduction", 0.01)
        effective_rate = max(0.05, base_rate - lobby_reduction)
        
        # Apply event modifiers
        if "tax_rate_add" in self.state.run.active_effects:
            effective_rate += self.state.run.active_effects["tax_rate_add"]
        
        # Calculate taxable income (simplified: use recent sales)
        taxable_income = self.state.run.total_sales * 0.2  # Assume 20% profit margin
        
        tax_due = taxable_income * effective_rate
        
        if self.state.run.cash >= tax_due:
            self.state.run.cash -= tax_due
            return tax_due
        else:
            # Can't pay full tax - add penalty
            self.state.run.cash -= self.state.run.cash  # Pay what we can
            self.state.add_notification(
                title="Tax Default",
                message=f"Unable to pay full taxes! Penalty applied.",
                notification_type="error"
            )
            return self.state.run.cash
    
    def _check_bankruptcy_risk(self) -> bool:
        """Check if player is at risk of bankruptcy."""
        threshold = self.config.get("bankruptcy_threshold", -5000)
        
        if self.state.run.cash < threshold:
            # Check if assets can cover
            net_worth = self.state.run.net_worth()
            
            if net_worth < 0:
                self.state.add_notification(
                    title="Bankruptcy Warning",
                    message="Your company is at risk of bankruptcy! Consider selling assets or getting a loan.",
                    notification_type="error"
                )
                return True
        
        return False
    
    def take_loan(self, amount: float, term_ticks: int = 60) -> tuple[bool, str, Optional[Loan]]:
        """
        Take out a loan.
        Returns (success, message, loan_object).
        """
        # Check maximum borrowing capacity
        max_loan = self.state.run.total_assets_value() * self.max_loan_ratio
        current_debt = sum(l.remaining_balance for l in self.state.run.loans.values())
        
        if current_debt + amount > max_loan:
            return False, f"Loan denied. Maximum debt limit reached.", None
        
        # Calculate interest rate based on risk
        interest_rate = self._calculate_interest_rate(amount, term_ticks)
        
        # Calculate payment using annuity formula
        if interest_rate > 0:
            payment = amount * interest_rate * (1 + interest_rate) ** term_ticks / \
                      ((1 + interest_rate) ** term_ticks - 1)
        else:
            payment = amount / term_ticks
        
        # Create loan
        loan = Loan(
            id=str(uuid.uuid4())[:8],
            principal=amount,
            interest_rate=interest_rate,
            term_ticks=term_ticks,
            remaining_ticks=term_ticks,
            payment_per_tick=payment,
        )
        
        # Disburse loan
        self.state.run.cash += amount
        self.state.run.add_loan(loan)
        
        return True, f"Loan approved: ${amount:.2f} at {interest_rate*100:.1f}% for {term_ticks} ticks", loan
    
    def _calculate_interest_rate(self, amount: float, term_ticks: int) -> float:
        """Calculate interest rate based on risk factors."""
        base_rate = self.base_interest_rate
        
        # Larger loans = higher rate
        size_factor = min(0.05, amount / 100000 * 0.01)
        
        # Longer terms = higher rate
        term_factor = min(0.03, term_ticks / 120 * 0.02)
        
        # Current debt level affects rate
        debt_ratio = self._get_debt_to_asset_ratio()
        debt_factor = min(0.1, debt_ratio * 0.05)
        
        # Economic phase affects rates
        phase_factor = {
            "normal": 0.0,
            "boom": -0.01,
            "recession": 0.02,
            "crisis": 0.05,
        }.get(self.state.economic_phase, 0.0)
        
        return base_rate + size_factor + term_factor + debt_factor + phase_factor
    
    def _get_debt_to_asset_ratio(self) -> float:
        """Calculate debt-to-asset ratio."""
        assets = self.state.run.total_assets_value()
        debt = sum(l.remaining_balance for l in self.state.run.loans.values())
        
        if assets <= 0:
            return 999.0
        
        return debt / assets
    
    def repay_loan_early(self, loan_id: str) -> tuple[bool, str, float]:
        """
        Repay a loan early.
        Returns (success, message, amount_paid).
        """
        loan = self.state.run.loans.get(loan_id)
        if not loan:
            return False, "Loan not found", 0.0
        
        remaining = loan.remaining_balance
        
        if self.state.run.cash < remaining:
            return False, f"Insufficient funds. Need ${remaining:.2f}", 0.0
        
        # Early repayment penalty (optional)
        penalty = remaining * 0.02  # 2% penalty
        total_due = remaining + penalty
        
        self.state.run.cash -= total_due
        self.state.run.remove_loan(loan_id)
        
        return True, f"Loan repaid early. Paid ${total_due:.2f} (includes ${penalty:.2f} penalty)", total_due
    
    def get_loan_options(self, requested_amount: float = None) -> List[Dict]:
        """Get available loan options."""
        max_loan = self.state.run.total_assets_value() * self.max_loan_ratio
        current_debt = sum(l.remaining_balance for l in self.state.run.loans.values())
        available = max(0, max_loan - current_debt)
        
        options = [
            {"term": 30, "name": "Short-term (30 ticks)"},
            {"term": 60, "name": "Medium-term (60 ticks)"},
            {"term": 120, "name": "Long-term (120 ticks)"},
        ]
        
        result = []
        for opt in options:
            amount = min(requested_amount or available, available)
            if amount <= 0:
                continue
            
            rate = self._calculate_interest_rate(amount, opt["term"])
            if rate > 0:
                payment = amount * rate * (1 + rate) ** opt["term"] / \
                          ((1 + rate) ** opt["term"] - 1)
            else:
                payment = amount / opt["term"]
            
            total_cost = payment * opt["term"]
            
            result.append({
                "term_ticks": opt["term"],
                "name": opt["name"],
                "max_amount": available,
                "interest_rate": rate * 100,
                "monthly_payment": payment,
                "total_cost": total_cost,
                "total_interest": total_cost - amount,
            })
        
        return result
    
    def get_financial_summary(self) -> Dict[str, Any]:
        """Get comprehensive financial summary."""
        assets = self.state.run.total_assets_value()
        liabilities = sum(l.remaining_balance for l in self.state.run.loans.values())
        net_worth = assets - liabilities
        
        debt_ratio = self._get_debt_to_asset_ratio()
        
        # Cash flow estimate
        income = self.state.run.income_per_tick()
        
        return {
            "cash": self.state.run.cash,
            "total_assets": assets,
            "total_liabilities": liabilities,
            "net_worth": net_worth,
            "debt_to_asset_ratio": debt_ratio,
            "credit_rating": self._get_credit_rating(debt_ratio),
            "estimated_income_per_tick": income,
            "active_loans": len(self.state.run.loans),
            "tax_rate": self._get_effective_tax_rate() * 100,
        }
    
    def _get_credit_rating(self, debt_ratio: float) -> str:
        """Get credit rating based on debt ratio."""
        if debt_ratio < 0.3:
            return "AAA"
        elif debt_ratio < 0.5:
            return "AA"
        elif debt_ratio < 0.7:
            return "A"
        elif debt_ratio < 1.0:
            return "BBB"
        elif debt_ratio < 1.5:
            return "BB"
        elif debt_ratio < 2.0:
            return "B"
        else:
            return "C"
    
    def _get_effective_tax_rate(self) -> float:
        """Get current effective tax rate."""
        base_rate = self.config.get("tax_rate", 0.15)
        lobby_reduction = self.state.run.lobbying_level * self.config.get("lobby_tax_reduction", 0.01)
        effective_rate = max(0.05, base_rate - lobby_reduction)
        
        if "tax_rate_add" in self.state.run.active_effects:
            effective_rate += self.state.run.active_effects["tax_rate_add"]
        
        return effective_rate
