"""Management view - HR, R&D, Marketing, and Lobbying tabs."""

import flet as ft
from typing import Dict, Any, List, Optional, Callable
from .widgets import (
    format_currency,
    create_card,
    create_progress_bar,
    create_section_header,
    create_empty_state,
    create_badge,
)


class ManagementView:
    """View for company management: HR, R&D, Marketing, Government."""
    
    def __init__(self, page: ft.Page, on_action: Callable = None):
        self.page = page
        self.on_action = on_action
        self.research_refs: Dict[str, Dict[str, ft.Ref]] = {}
        
        self._build()
    
    def _build(self):
        """Build the management view with tabs."""
        self.hr_tab = self._build_hr_tab()
        self.rd_tab = self._build_rd_tab()
        self.marketing_tab = self._build_marketing_tab()
        self.lobbying_tab = self._build_lobbying_tab()
        
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[
                ft.Tab(text="HR", content=self.hr_tab),
                ft.Tab(text="R&D", content=self.rd_tab),
                ft.Tab(text="Marketing", content=self.marketing_tab),
                ft.Tab(text="Government", content=self.lobbying_tab),
            ],
            expand=True,
        )
        
        self.content = ft.Column([self.tabs], expand=True)
    
    def _build_hr_tab(self) -> ft.Column:
        """Build HR management tab."""
        self.total_workers_ref = ft.Ref()
        self.avg_morale_ref = ft.Ref()
        self.total_salary_ref = ft.Ref()
        
        return ft.Column([
            ft.Text("Human Resources", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("Total Workers", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.total_workers_ref, size=24, weight=ft.FontWeight.BOLD),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.BLUE_50,
                    border_radius=8,
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Avg Morale", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.avg_morale_ref, size=24, weight=ft.FontWeight.BOLD),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.GREEN_50,
                    border_radius=8,
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Total Salary/Tick", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.total_salary_ref, size=24, weight=ft.FontWeight.BOLD),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.AMBER_50,
                    border_radius=8,
                ),
            ], wrap=True),
            ft.Container(height=20),
            ft.Row([
                ft.ElevatedButton("Hire Worker", icon=ft.icons.PERSON_ADD, on_click=self._on_hire),
                ft.ElevatedButton("Fire Worker", icon=ft.icons.PERSON_REMOVE, on_click=self._on_fire),
                ft.ElevatedButton("Boost Morale", icon=ft.icons.CELEBRATION, on_click=self._on_boost_morale),
            ]),
        ], spacing=16, expand=True)
    
    def _build_rd_tab(self) -> ft.Column:
        """Build R&D tab with research tree."""
        self.research_level_ref = ft.Ref()
        self.active_research_ref = ft.Ref()
        self.research_tree = ft.Column([], spacing=12)
        
        return ft.Column([
            ft.Text("Research & Development", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("Research Level", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.research_level_ref, size=24, weight=ft.FontWeight.BOLD),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.PURPLE_50,
                    border_radius=8,
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Active Research", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.active_research_ref, size=16),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.BLUE_50,
                    border_radius=8,
                ),
            ]),
            ft.Container(height=20),
            ft.Text("Technology Tree", size=16, weight=ft.FontWeight.BOLD),
            self.research_tree,
        ], spacing=16, expand=True)
    
    def _build_marketing_tab(self) -> ft.Column:
        """Build Marketing tab."""
        self.brand_awareness_ref = ft.Ref()
        self.active_campaigns_ref = ft.Ref()
        self.campaign_list = ft.Column([], spacing=8)
        
        return ft.Column([
            ft.Text("Marketing", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("Brand Awareness", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.brand_awareness_ref, size=24, weight=ft.FontWeight.BOLD),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.PINK_50,
                    border_radius=8,
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Active Campaigns", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.active_campaigns_ref, size=24, weight=ft.FontWeight.BOLD),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.ORANGE_50,
                    border_radius=8,
                ),
            ]),
            ft.Container(height=20),
            ft.Card(
                content=ft.Container(
                    content=ft.Column([
                        ft.Text("Start New Campaign", size=16, weight=ft.FontWeight.BOLD),
                        ft.Dropdown(
                            label="Campaign Type",
                            options=[
                                ft.dropdown.Option("social_media", "Social Media"),
                                ft.dropdown.Option("tv_ad", "TV Advertisement"),
                                ft.dropdown.Option("influencer", "Influencer Partnership"),
                            ],
                            width=300,
                        ),
                        ft.Slider(min=0, max=10000, divisions=100, label="{value}"),
                        ft.ElevatedButton(
                            "Launch Campaign",
                            icon=ft.icons.ROCKET_LAUNCH,
                            on_click=self._on_launch_campaign,
                        ),
                    ], spacing=12),
                    padding=ft.padding.all(16),
                ),
            ),
            ft.Divider(),
            ft.Text("Active Campaigns", size=16, weight=ft.FontWeight.BOLD),
            self.campaign_list,
        ], spacing=16, expand=True)
    
    def _build_lobbying_tab(self) -> ft.Column:
        """Build Government/Lobbying tab."""
        self.lobbying_level_ref = ft.Ref()
        self.corruption_level_ref = ft.Ref()
        self.tax_rate_ref = ft.Ref()
        
        return ft.Column([
            ft.Text("Government Relations", size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Text("Lobbying Level", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.lobbying_level_ref, size=24, weight=ft.FontWeight.BOLD),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.INDIGO_50,
                    border_radius=8,
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Corruption Level", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.corruption_level_ref, size=24, weight=ft.FontWeight.BOLD),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.RED_50,
                    border_radius=8,
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Text("Tax Rate", size=12, color=ft.colors.GREY_600),
                        ft.Text(ref=self.tax_rate_ref, size=24, weight=ft.FontWeight.BOLD),
                    ]),
                    padding=ft.padding.all(16),
                    bgcolor=ft.colors.GREEN_50,
                    border_radius=8,
                ),
            ], wrap=True),
            ft.Container(height=20),
            ft.Card(
                content=ft.Container(
                    content=ft.Column([
                        ft.Text("Lobbying Actions", size=16, weight=ft.FontWeight.BOLD),
                        ft.Text("Increase lobbying to reduce taxes. Warning: increases corruption risk.", size=12),
                        ft.Divider(),
                        ft.Row([
                            ft.ElevatedButton("Lobby for Tax Cut", icon=ft.icons.TRENDING_DOWN, on_click=lambda e: self._on_lobby("tax_cut")),
                            ft.ElevatedButton("Request Subsidy", icon=ft.icons.GRANT, on_click=lambda e: self._on_lobby("subsidy")),
                        ], wrap=True),
                    ], spacing=12),
                    padding=ft.padding.all(16),
                ),
            ),
            ft.Container(
                content=ft.Row([
                    ft.Icon(ft.icons.WARNING, color=ft.colors.AMBER),
                    ft.Text("High corruption levels may trigger investigations!", color=ft.colors.AMBER_800),
                ]),
                bgcolor=ft.colors.AMBER_50,
                padding=ft.padding.all(12),
                border_radius=8,
            ),
        ], spacing=16, expand=True)
    
    def update(self, state: Dict[str, Any]):
        """Update management view with current state."""
        run_state = state.get("run", {})
        
        if self.total_workers_ref.current:
            self.total_workers_ref.current.value = str(run_state.get("total_workers", 0))
        if self.avg_morale_ref.current:
            self.avg_morale_ref.current.value = f"{run_state.get('average_morale', 100):.0f}%"
        if self.research_level_ref.current:
            self.research_level_ref.current.value = str(run_state.get("research_level", 0))
        if self.active_research_ref.current:
            active = run_state.get("active_research")
            self.active_research_ref.current.value = active if active else "None"
        if self.brand_awareness_ref.current:
            self.brand_awareness_ref.current.value = f"{run_state.get('brand_awareness', 0):.1f}"
        if self.active_campaigns_ref.current:
            campaigns = run_state.get("marketing_campaigns", [])
            active_count = len([c for c in campaigns if c.get("duration_ticks", 0) > 0])
            self.active_campaigns_ref.current.value = str(active_count)
        if self.lobbying_level_ref.current:
            self.lobbying_level_ref.current.value = str(run_state.get("lobbying_level", 0))
        if self.corruption_level_ref.current:
            self.corruption_level_ref.current.value = f"{run_state.get('corruption_level', 0) * 100:.1f}%"
        if self.tax_rate_ref.current:
            self.tax_rate_ref.current.value = f"{run_state.get('tax_rate_override', 0.15) * 100:.1f}%"
        
        self._update_research_tree(run_state.get("research_projects", {}))
        self.page.update()
    
    def _update_research_tree(self, research_projects: Dict[str, Any]):
        """Update research tree display."""
        self.research_tree.controls.clear()
        
        if not research_projects:
            self.research_tree.controls.append(
                create_empty_state(ft.icons.SCIENCE, "No Research Projects", "Research projects will appear here")
            )
            return
        
        for proj_id, proj_data in research_projects.items():
            name = proj_data.get("name", proj_id)
            status = proj_data.get("status", "locked")
            progress = proj_data.get("progress", 0)
            time_required = proj_data.get("time_required", 60)
            cost = proj_data.get("cost", 500)
            
            status_info = {
                "locked": ("🔒", ft.colors.GREY),
                "available": ("✓", ft.colors.BLUE),
                "in_progress": ("⚙️", ft.colors.AMBER),
                "completed": ("✅", ft.colors.GREEN),
            }
            icon, color = status_info.get(status, ("?", ft.colors.GREY))
            
            card = ft.Card(
                content=ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Text(icon, size=20),
                            ft.Text(name, size=14, weight=ft.FontWeight.BOLD),
                            ft.Container(width=None),
                            create_badge(status.upper(), color),
                        ]),
                        ft.Text(proj_data.get("description", ""), size=12, color=ft.colors.GREY_600),
                        ft.ProgressBar(value=progress / max(1, time_required)) if status == "in_progress" else ft.Container(),
                        ft.Row([
                            ft.Text(f"Cost: {format_currency(cost)}", size=12),
                            ft.Container(width=None),
                            ft.ElevatedButton(
                                "Start" if status == "available" else "Continue",
                                disabled=status not in ["available", "in_progress"],
                                on_click=lambda e, pid=proj_id: self._on_start_research(pid),
                            ),
                        ]) if status != "completed" else ft.Container(),
                    ], spacing=8),
                    padding=ft.padding.all(12),
                ),
                elevation=1,
            )
            self.research_tree.controls.append(card)
    
    def _on_hire(self, e):
        if self.on_action:
            self.on_action("hire_worker")
    
    def _on_fire(self, e):
        if self.on_action:
            self.on_action("fire_worker")
    
    def _on_boost_morale(self, e):
        if self.on_action:
            self.on_action("boost_morale")
    
    def _on_start_research(self, project_id: str):
        if self.on_action:
            self.on_action("start_research", project_id)
    
    def _on_launch_campaign(self, e):
        if self.on_action:
            self.on_action("launch_campaign")
    
    def _on_lobby(self, action: str):
        if self.on_action:
            self.on_action("lobby", action)
    
    def get_view(self) -> ft.Column:
        return self.content
