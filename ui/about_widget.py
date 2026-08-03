"""About/Credits widget for MAroUploadEr V1.

Professional glass morphism design showcasing developer credits,
skills, and contact information with a modern aesthetic.
"""

from PyQt6.QtCore import Qt, QUrl, QSize
from PyQt6.QtGui import QDesktopServices, QFont, QPixmap
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class GlassCard(QWidget):
    """Glass morphism card widget with blur and transparency effect."""

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self.setStyleSheet("""
            GlassCard {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 rgba(26, 26, 46, 0.7),
                    stop: 1 rgba(13, 13, 13, 0.5)
                );
                border: 1px solid rgba(0, 212, 255, 0.2);
                border-radius: 20px;
            }
            GlassCard:hover {
                border: 1px solid rgba(0, 212, 255, 0.5);
            }
        """)


class SkillBadge(QWidget):
    """Individual skill badge widget."""

    def __init__(self, text: str, color: str = "#00d4ff") -> None:
        super().__init__()
        self.setFixedHeight(32)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 12, 4)
        label = QLabel(text)
        label.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-size: 11px;
                font-weight: 600;
                background: transparent;
            }}
        """)
        layout.addWidget(label)
        self.setStyleSheet(f"""
            SkillBadge {{
                background: rgba(0, 212, 255, 0.08);
                border: 1px solid rgba(0, 212, 255, 0.2);
                border-radius: 16px;
            }}
            SkillBadge:hover {{
                background: rgba(0, 212, 255, 0.15);
                border-color: {color};
            }}
        """)


class AboutWidget(QWidget):
    """Professional about/credits page with glass morphism design."""

    def __init__(self, parent: QWidget = None) -> None:
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self) -> None:
        scroll = QVBoxLayout(self)
        scroll.setContentsMargins(0, 0, 0, 0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
        """)

        container = QWidget()
        container.setStyleSheet("background: transparent;")
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(24, 24, 24, 24)
        container_layout.setSpacing(20)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # ============================================================
        # Hero Section - Glass morphism developer card
        # ============================================================
        hero_card = GlassCard()
        hero_card.setMinimumHeight(480)
        hero_card.setStyleSheet("""
            GlassCard {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 rgba(26, 26, 46, 0.8),
                    stop: 0.5 rgba(15, 15, 35, 0.6),
                    stop: 1 rgba(10, 10, 25, 0.4)
                );
                border: 1px solid rgba(0, 212, 255, 0.3);
                border-radius: 24px;
            }
        """)

        hero_layout = QVBoxLayout(hero_card)
        hero_layout.setContentsMargins(40, 40, 40, 40)
        hero_layout.setSpacing(16)
        hero_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Verification badge
        badge_row = QWidget()
        badge_row.setStyleSheet("background: transparent;")
        badge_layout = QHBoxLayout(badge_row)
        badge_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge_layout.setSpacing(8)

        verified_badge = QLabel("✓")
        verified_badge.setFixedSize(28, 28)
        verified_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        verified_badge.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                    stop:0 #00d4ff, stop:1 #0090ff);
                color: white;
                font-size: 16px;
                font-weight: bold;
                border-radius: 14px;
            }
        """)

        meta_verified = QLabel("Meta Verified")
        meta_verified.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 14px;
                font-weight: bold;
                background: rgba(0, 212, 255, 0.1);
                padding: 4px 16px;
                border: 1px solid rgba(0, 212, 255, 0.3);
                border-radius: 20px;
            }
        """)

        badge_layout.addWidget(verified_badge)
        badge_layout.addWidget(meta_verified)
        hero_layout.addWidget(badge_row)

        # Developer name
        name_label = QLabel("Dr. Maru_Faltas")
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 36px;
                font-weight: bold;
                background: transparent;
            }
        """)
        hero_layout.addWidget(name_label)

        # Title
        title_label = QLabel("Software Engineer · Full Stack Developer · AI Specialist")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                color: rgba(0, 212, 255, 0.9);
                font-size: 14px;
                font-weight: 500;
                background: transparent;
            }
        """)
        hero_layout.addWidget(title_label)

        # Divider
        divider = QLabel("━━━━━━━━━━━━━━━━━━━━")
        divider.setAlignment(Qt.AlignmentFlag.AlignCenter)
        divider.setStyleSheet("color: rgba(0, 212, 255, 0.3); font-size: 12px; background: transparent;")
        hero_layout.addWidget(divider)

        # Description
        desc = QLabel(
            "Professional software developer specializing in building\n"
            "high-performance desktop applications, web platforms,\n"
            "and AI-powered solutions with cutting-edge technology."
        )
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.7);
                font-size: 13px;
                line-height: 1.6;
                background: transparent;
            }
        """)
        hero_layout.addWidget(desc)

        # WhatsApp Contact Button
        whatsapp_btn = QPushButton("📱 WhatsApp: 01203269049")
        whatsapp_btn.setFixedHeight(48)
        whatsapp_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        whatsapp_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #25D366, stop:1 #128C7E);
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: none;
                border-radius: 24px;
                padding: 10px 32px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #2ecc71, stop:1 #1da851);
            }
            QPushButton:pressed {
                background: #128C7E;
            }
        """)
        whatsapp_btn.clicked.connect(lambda: QDesktopServices.openUrl(
            QUrl("https://wa.me/201203269049")
        ))

        btn_wrapper = QWidget()
        btn_wrapper.setStyleSheet("background: transparent;")
        btn_wrapper_layout = QHBoxLayout(btn_wrapper)
        btn_wrapper_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_wrapper_layout.addWidget(whatsapp_btn)
        hero_layout.addWidget(btn_wrapper)

        container_layout.addWidget(hero_card)

        # ============================================================
        # Skills Section
        # ============================================================
        skills_card = GlassCard()
        skills_layout = QVBoxLayout(skills_card)
        skills_layout.setContentsMargins(32, 24, 32, 24)
        skills_layout.setSpacing(16)

        skills_header = QLabel("⚡ Technologies & Skills")
        skills_header.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }
        """)
        skills_layout.addWidget(skills_header)

        skill_groups = [
            ("Languages", ["Python", "JavaScript", "TypeScript", "C++", "Java", "Dart", "SQL", "HTML/CSS"],
             "#00d4ff"),
            ("Frameworks", ["PyQt6", "React", "Vue.js", "Node.js", "Flutter", "Flask", "FastAPI", "Django"],
             "#2ecc71"),
            ("Tools & Platforms", ["Git", "Docker", "Figma", "Photoshop", "AWS", "Firebase", "PostgreSQL", "Redis"],
             "#f39c12"),
            ("Specialties", ["Desktop Apps", "Web Apps", "Mobile Apps", "UI/UX Design", "AI Integration",
                           "Database Design", "API Development", "Cloud Solutions"],
             "#9b59b6"),
        ]

        for group_name, skills, color in skill_groups:
            group_widget = QWidget()
            group_widget.setStyleSheet("background: transparent;")
            group_layout = QVBoxLayout(group_widget)
            group_layout.setContentsMargins(0, 4, 0, 4)
            group_layout.setSpacing(8)

            group_header = QLabel(group_name)
            group_header.setStyleSheet(f"color: {color}; font-size: 13px; font-weight: bold; background: transparent;")
            group_layout.addWidget(group_header)

            badges_row = QWidget()
            badges_row.setStyleSheet("background: transparent;")
            badges_layout = QHBoxLayout(badges_row)
            badges_layout.setContentsMargins(0, 0, 0, 0)
            badges_layout.setSpacing(8)
            badges_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

            for skill in skills:
                badge = SkillBadge(skill, color)
                badges_layout.addWidget(badge)

            badges_layout.addStretch()
            group_layout.addWidget(badges_row)
            skills_layout.addWidget(group_widget)

        container_layout.addWidget(skills_card)

        # ============================================================
        # Services Section
        # ============================================================
        services_card = GlassCard()
        services_layout = QVBoxLayout(services_card)
        services_layout.setContentsMargins(32, 24, 32, 24)
        services_layout.setSpacing(16)

        services_header = QLabel("💼 Services Offered")
        services_header.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }
        """)
        services_layout.addWidget(services_header)

        services = [
            ("🖥", "Desktop Applications", "Professional Windows/macOS apps with modern UI"),
            ("🌐", "Web Development", "Full-stack web platforms and dashboards"),
            ("📱", "Mobile Applications", "Cross-platform apps for iOS and Android"),
            ("🤖", "AI Integration", "Smart features and automation solutions"),
            ("🎨", "UI/UX Design", "Beautiful, intuitive interface design"),
            ("☁", "Cloud Solutions", "Scalable cloud architecture and deployment"),
        ]

        services_grid = QWidget()
        services_grid.setStyleSheet("background: transparent;")
        grid_layout = QVBoxLayout(services_grid)
        grid_layout.setSpacing(12)

        for icon, title, desc_text in services:
            service_item = QWidget()
            service_item.setStyleSheet("""
                QWidget {
                    background: rgba(0, 212, 255, 0.05);
                    border: 1px solid rgba(0, 212, 255, 0.1);
                    border-radius: 12px;
                }
                QWidget:hover {
                    background: rgba(0, 212, 255, 0.1);
                    border-color: rgba(0, 212, 255, 0.3);
                }
            """)
            item_layout = QHBoxLayout(service_item)
            item_layout.setContentsMargins(16, 12, 16, 12)
            item_layout.setSpacing(16)

            icon_label = QLabel(icon)
            icon_label.setStyleSheet("font-size: 24px; background: transparent;")
            item_layout.addWidget(icon_label)

            text_layout = QVBoxLayout()
            text_layout.setSpacing(2)
            t_title = QLabel(title)
            t_title.setStyleSheet("color: #e0e0e0; font-size: 14px; font-weight: bold; background: transparent;")
            t_desc = QLabel(desc_text)
            t_desc.setStyleSheet("color: #7f8c8d; font-size: 12px; background: transparent;")
            text_layout.addWidget(t_title)
            text_layout.addWidget(t_desc)
            item_layout.addLayout(text_layout, stretch=1)

            grid_layout.addWidget(service_item)

        services_layout.addWidget(services_grid)
        container_layout.addWidget(services_card)

        # ============================================================
        # Contact Section
        # ============================================================
        contact_card = GlassCard()
        contact_layout = QVBoxLayout(contact_card)
        contact_layout.setContentsMargins(32, 24, 32, 24)
        contact_layout.setSpacing(16)
        contact_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        contact_header = QLabel("📬 Get In Touch")
        contact_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        contact_header.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }
        """)
        contact_layout.addWidget(contact_header)

        contact_info = QLabel(
            "📱 WhatsApp: 01203269049\n"
            "💻 Building all types of applications\n"
            "🎯 Available for freelance projects"
        )
        contact_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        contact_info.setStyleSheet("""
            QLabel {
                color: rgba(255,255,255,0.7);
                font-size: 13px;
                line-height: 1.8;
                background: transparent;
            }
        """)
        contact_layout.addWidget(contact_info)

        # WhatsApp button again at bottom
        wa_btn2 = QPushButton("📱 Contact via WhatsApp")
        wa_btn2.setFixedHeight(44)
        wa_btn2.setCursor(Qt.CursorShape.PointingHandCursor)
        wa_btn2.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #25D366, stop:1 #128C7E);
                color: white;
                font-size: 15px;
                font-weight: bold;
                border: none;
                border-radius: 22px;
                padding: 8px 32px;
                max-width: 280px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 #2ecc71, stop:1 #1da851);
            }
        """)
        wa_btn2.clicked.connect(lambda: QDesktopServices.openUrl(
            QUrl("https://wa.me/201203269049")
        ))

        wa_wrapper = QWidget()
        wa_wrapper.setStyleSheet("background: transparent;")
        wa_wrapper_layout = QHBoxLayout(wa_wrapper)
        wa_wrapper_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wa_wrapper_layout.addWidget(wa_btn2)
        contact_layout.addWidget(wa_wrapper)

        container_layout.addWidget(contact_card)

        # ============================================================
        # Footer
        # ============================================================
        footer = QLabel(
            "MAroUploadEr V1\n"
            "Created By Maru Faltas © 2026\n"
            "All rights reserved"
        )
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("""
            QLabel {
                color: rgba(255,255,255,0.3);
                font-size: 11px;
                background: transparent;
                padding: 16px;
            }
        """)
        container_layout.addWidget(footer)

        scroll_area.setWidget(container)
        scroll.addWidget(scroll_area)
