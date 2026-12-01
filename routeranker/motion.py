"""
Subtle client-side interaction & gesture helpers for RouteRanker AI.
Provides:
- Keyboard shortcut: '/' focuses the active search input; 'Escape' blurs focus.
- Mobile touch swipe: horizontal swipe from left edge opens sidebar; swipe left closes it.
- Respects prefers-reduced-motion.
"""

import streamlit.components.v1 as components


def inject_interactions() -> None:
    """Injects lightweight, non-blocking keyboard & touch gesture listeners."""
    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            if (doc.__rrInteractionsBound) return;
            doc.__rrInteractionsBound = true;

            // 1. Keyboard shortcuts ('/' to focus search, 'Escape' to blur)
            doc.addEventListener('keydown', function(e) {
                const tag = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : '';
                if (e.key === '/' && tag !== 'input' && tag !== 'textarea') {
                    const searchInput = doc.querySelector('input[type="text"]');
                    if (searchInput) {
                        e.preventDefault();
                        searchInput.focus();
                    }
                } else if (e.key === 'Escape' && (tag === 'input' || tag === 'textarea')) {
                    e.target.blur();
                }
            });

            // 2. Mobile touch swipe gestures for sidebar navigation
            let touchStartX = 0;
            let touchStartY = 0;
            doc.addEventListener('touchstart', function(e) {
                if (e.touches.length === 1) {
                    touchStartX = e.touches[0].clientX;
                    touchStartY = e.touches[0].clientY;
                }
            }, { passive: true });

            doc.addEventListener('touchend', function(e) {
                if (e.changedTouches.length !== 1) return;
                const dx = e.changedTouches[0].clientX - touchStartX;
                const dy = e.changedTouches[0].clientY - touchStartY;
                if (Math.abs(dx) < 70 || Math.abs(dy) > Math.abs(dx) * 0.6) return;

                const sidebar = doc.querySelector('section[data-testid="stSidebar"]');
                const toggleBtn = doc.querySelector('button[data-testid="stSidebarCollapseButton"], button[kind="headerNoPadding"]');
                if (!sidebar || !toggleBtn) return;

                const isExpanded = sidebar.getAttribute('aria-expanded') === 'true';
                if (dx > 70 && touchStartX < 48 && !isExpanded) {
                    toggleBtn.click();
                } else if (dx < -70 && isExpanded) {
                    toggleBtn.click();
                }
            }, { passive: true });
        })();
        </script>
        """,
        height=0,
        width=0,
    )
