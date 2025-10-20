from pathlib import Path
from shiny import App, render, ui, reactive
import pandas as pd

from dashboard.shared import RealTimeStreamer
from modules import tab1, tab2, tab3

streamer = RealTimeStreamer()
shared_df = reactive.Value(pd.DataFrame())
streaming_active = reactive.Value(False)

# -------------------------------------------------------------
# 탭 정의
# -------------------------------------------------------------
TAB_DEFINITIONS = [
    {"id": "operation", "label": "현장 운영 담당자", "icon": "fa-solid fa-gears", "content": tab1.tab_ui},
    {"id": "qc", "label": "품질관리팀", "icon": "fa-solid fa-clipboard-check", "content": tab2.tab_ui},
    {"id": "analyst", "label": "데이터 분석가", "icon": "fa-solid fa-chart-line", "content": tab3.tab_ui},
]

TAB_CONTENT = {tab["id"]: tab["content"] for tab in TAB_DEFINITIONS}
DEFAULT_TAB = TAB_DEFINITIONS[0]["id"]

# -------------------------------------------------------------
# 스타일
# -------------------------------------------------------------
app_assets = """
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
<style>
/* ========== 기본 레이아웃 ========== */
html, body { height: 100%; margin: 0; padding: 0; overflow: hidden; }
body { background: #383636; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
#shiny-app-container { height: 100vh; display: flex; flex-direction: column; }

.outer-container {
    background: #000000; border-radius: 32px; padding: 16px; margin: 20px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5); height: calc(100vh - 40px);
    display: flex; flex-direction: column;
}

.inner-container {
    border-radius: 24px; overflow: hidden; flex: 1;
    display: flex; flex-direction: column;
}

/* ========== 사이드바 ========== */
.bslib-sidebar-layout { 
    transition: grid-template-columns 0.3s ease; 
    height: 100%; 
    background: transparent !important; 
}

.bslib-sidebar-layout > aside {
    background: #2A2D30 !important; 
    border: none !important; 
    padding: 32px 20px !important;
    display: flex !important; 
    flex-direction: column; 
    gap: 24px;
    transition: transform 0.3s ease; 
    overflow: visible !important;  /* ✅ visible로 변경 */
    position: relative;
}

/* 🔒 Shiny 기본 collapse 버튼 제거 (sidebar-toggle 제외) */
.bslib-sidebar-layout > aside > button:not(#sidebar-toggle),
.bslib-sidebar-layout .collapse-toggle:not(#sidebar-toggle) { 
    display: none !important; 
    visibility: hidden !important;
    pointer-events: none !important;
}

.sidebar-shell { 
    width: 100%; 
    display: flex; 
    flex-direction: column; 
    height: 100%; 
}

.sidebar-header { 
    display: flex; 
    align-items: flex-start; 
    justify-content: space-between; 
    gap: 12px; 
    margin-bottom: 24px;
    position: relative;
    z-index: 100;
}

.sidebar-title {
    display: flex; 
    flex-direction: column; 
    align-items: flex-start; 
    gap: 4px;
    color: #ffffff; 
    text-transform: uppercase; 
    letter-spacing: 0.08em; 
    font-weight: 700;
    transition: opacity 0.3s ease;
}
.sidebar-title span:last-child { 
    font-size: 12px; 
    opacity: 0.7; 
    letter-spacing: 0.2em; 
}

/* ✅ 토글 버튼 스타일 개선 */
#sidebar-toggle {
    width: 42px !important; 
    height: 42px !important; 
    border-radius: 14px !important;
    border: 1px solid rgba(255, 255, 255, 0.18) !important;
    background: rgba(255, 255, 255, 0.08) !important; 
    color: #ffffff !important;
    display: flex !important; 
    align-items: center !important; 
    justify-content: center !important;
    cursor: pointer !important; 
    transition: all 0.3s ease !important;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25) !important;
    flex-shrink: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    z-index: 1000 !important;
    position: relative !important;
    visibility: visible !important;
    opacity: 1 !important;
    pointer-events: auto !important;
}

#sidebar-toggle:hover {
    background: rgba(74, 144, 226, 0.85) !important;
    border-color: rgba(74, 144, 226, 0.9) !important;
}

#sidebar-toggle i { 
    font-size: 18px !important; 
    transition: transform 0.3s ease !important;
    pointer-events: none !important;
}

/* ✅ 접힌 상태에서도 토글 버튼 표시 */
body.sidebar-collapsed #sidebar-toggle {
    background: rgba(74, 144, 226, 0.9) !important;
    border-color: rgba(74, 144, 226, 1) !important;
    visibility: visible !important;
    opacity: 1 !important;
    pointer-events: auto !important;
    display: flex !important;
}

body.sidebar-collapsed #sidebar-toggle i { 
    transform: rotate(180deg) !important; 
}

#sidebar-nav {
    display: flex; 
    flex-direction: column; 
    gap: 8px; 
    flex: 1;
    transition: opacity 0.3s ease;
}

.sidebar-nav-item {
    display: flex; 
    align-items: center; 
    gap: 12px; 
    padding: 12px 16px;
    border-radius: 12px; 
    color: #ecf0f1; 
    font-weight: 600; 
    font-size: 15px;
    cursor: pointer; 
    transition: all 0.2s ease;
}
.sidebar-nav-item:hover { 
    background: rgba(255, 255, 255, 0.08); 
    transform: translateX(4px); 
}
.sidebar-nav-item.active { 
    background: #4A90E2; 
    color: #ffffff; 
    box-shadow: 0 4px 12px rgba(74, 144, 226, 0.25); 
}
.sidebar-nav-item i { 
    width: 20px; 
    text-align: center; 
}

/* 사이드바 접힘 상태 */
body.sidebar-collapsed .bslib-sidebar-layout { 
    grid-template-columns: 100px 1fr !important;  /* ✅ 100px */
}
body.sidebar-collapsed .bslib-sidebar-layout > aside { 
    transform: translateX(calc(-100% + 100px));  /* ✅ 100px */
    padding: 24px 12px !important; 
}
body.sidebar-collapsed .sidebar-title,
body.sidebar-collapsed #sidebar-nav { 
    opacity: 0; 
    pointer-events: none; 
}
body.sidebar-collapsed .sidebar-header { 
    justify-content: flex-end; 
}

.bslib-sidebar-layout > div.main {
    background: #F3F4F5 !important; 
    padding: 32px !important;
    display: flex; 
    justify-content: center; 
    overflow: auto;
}
.main-scroll-container { 
    flex: 1; 
    width: 100%; 
    max-width: 1400px; 
    overflow-y: auto; 
}

/* ========== 컨텐츠 스타일 ========== */
.page-fluid { background: transparent !important; padding: 0; }
.main-content-card {
    background: #ffffff; 
    border-radius: 24px; 
    padding: 32px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08); 
    margin-bottom: 24px;
}

.tab-header { margin-bottom: 24px; }
.tab-header h2 {
    color: #2A2D30; 
    font-weight: 700; 
    font-size: 28px; 
    margin: 0 0 8px 0;
    display: flex; 
    align-items: center; 
    gap: 12px;
}
.tab-header h2 i { font-size: 32px; }
.tab-header p { color: #7f8c8d; font-size: 15px; margin: 0; }

.control-buttons { 
    display: grid; 
    grid-template-columns: repeat(3, 1fr); 
    gap: 16px; 
    margin-bottom: 24px; 
}

/* ✅ 버튼 가로 텍스트 */
.btn-enhanced {
    height: 56px; 
    border-radius: 14px; 
    font-weight: 600; 
    font-size: 16px; 
    border: none;
    display: flex; 
    flex-direction: row; 
    align-items: center; 
    justify-content: center; 
    gap: 10px;
    transition: all 0.3s ease; 
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    white-space: nowrap;
}
.btn-enhanced:hover { 
    transform: translateY(-2px); 
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15); 
}
.btn-enhanced:active { transform: translateY(0); }

.btn-start { 
    background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%); 
    color: white; 
}
.btn-start:hover { 
    background: linear-gradient(135deg, #229954 0%, #27ae60 100%); 
}
.btn-stop { 
    background: linear-gradient(135deg, #f39c12 0%, #f1c40f 100%); 
    color: white; 
}
.btn-stop:hover { 
    background: linear-gradient(135deg, #d68910 0%, #f39c12 100%); 
}
.btn-reset { 
    background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%); 
    color: white; 
}
.btn-reset:hover { 
    background: linear-gradient(135deg, #c0392b 0%, #a93226 100%); 
}

.progress-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 16px; 
    padding: 20px 28px; 
    margin-bottom: 24px;
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.25);
}
.progress-text { 
    color: white; 
    font-size: 18px; 
    font-weight: 600; 
    margin: 0; 
    display: flex; 
    align-items: center; 
    gap: 12px; 
}
.progress-text i { font-size: 22px; }

.datagrid-container { 
    background: #ffffff; 
    border-radius: 16px; 
    padding: 24px; 
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06); 
}
.datagrid-header {
    display: flex; 
    align-items: center; 
    gap: 10px; 
    margin-bottom: 16px;
    color: #2A2D30; 
    font-weight: 600; 
    font-size: 18px;
}
.datagrid-header i { color: #4A90E2; font-size: 20px; }

.shiny-data-grid { 
    font-size: 14px !important; 
    border-radius: 12px; 
    overflow: hidden; 
}
.shiny-data-grid thead { 
    background: linear-gradient(135deg, #4A90E2 0%, #357ABD 100%); 
}
.shiny-data-grid thead th { 
    font-weight: 600; 
    padding: 14px 12px; 
    border: none; 
    color: #2A2D30; 
}
.shiny-data-grid tbody tr { 
    transition: background-color 0.2s ease; 
}
.shiny-data-grid tbody tr:hover { 
    background-color: #f8f9fa; 
}
.shiny-data-grid tbody td { 
    padding: 12px; 
    border-bottom: 1px solid #ecf0f1; 
}
.shiny-output-data-frame { 
    min-height: 550px !important; 
}
.shiny-data-grid table { 
    transition: opacity 0.15s ease-in-out; 
}

.divider { 
    height: 2px; 
    background: linear-gradient(90deg, transparent, #e0e0e0, transparent); 
    margin: 24px 0; 
}

/* 탭별 색상 */
.tab-operation .tab-header h2 i, 
.tab-operation .datagrid-header i { color: #4A90E2; }
.tab-operation .progress-card, 
.tab-operation .shiny-data-grid thead { 
    background: linear-gradient(135deg, #4A90E2 0%, #357ABD 100%); 
}

.tab-qc .tab-header h2 i, 
.tab-qc .datagrid-header i { color: #e74c3c; }
.tab-qc .progress-card, 
.tab-qc .shiny-data-grid thead { 
    background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%); 
}

.tab-analyst .tab-header h2 i, 
.tab-analyst .datagrid-header i { color: #9b59b6; }
.tab-analyst .progress-card, 
.tab-analyst .shiny-data-grid thead { 
    background: linear-gradient(135deg, #9b59b6 0%, #8e44ad 100%); 
}
</style>

<script>
(function() {
    function initSidebar() {
        console.log('Initializing sidebar...');
        
        const nav = document.getElementById('sidebar-nav');
        const hidden = document.getElementById('active_tab');
        const toggleBtn = document.getElementById('sidebar-toggle');
        
        if (!nav || !hidden) {
            console.log('Nav or hidden input not found');
            return;
        }

        // ✅ 탭 활성화 함수
        function setActive(tabId, emit) {
            if (!tabId) return;
            nav.querySelectorAll('.sidebar-nav-item').forEach((el) => {
                el.classList.toggle('active', el.dataset.tab === tabId);
            });
            hidden.value = tabId;
            if (emit && window.Shiny) {
                window.Shiny.setInputValue('active_tab', tabId, { priority: 'event' });
            }
        }

        // ✅ 탭 클릭 이벤트
        nav.querySelectorAll('.sidebar-nav-item').forEach((el) => {
            if (el.dataset.bound !== 'true') {
                el.dataset.bound = 'true';
                el.addEventListener('click', () => {
                    console.log('Tab clicked:', el.dataset.tab);
                    setActive(el.dataset.tab, true);
                });
            }
        });

        // ✅ 토글 버튼 이벤트
        if (toggleBtn) {
            console.log('Toggle button found:', toggleBtn);
            
            if (toggleBtn.dataset.bound !== 'true') {
                toggleBtn.dataset.bound = 'true';
                
                toggleBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    
                    const isCollapsed = document.body.classList.contains('sidebar-collapsed');
                    console.log('Toggle clicked, current collapsed:', isCollapsed);
                    
                    document.body.classList.toggle('sidebar-collapsed');
                    
                    console.log('Toggle completed, new collapsed:', document.body.classList.contains('sidebar-collapsed'));
                });
            }
        } else {
            console.log('Toggle button NOT found!');
        }

        // 초기 활성 탭 설정
        setActive(hidden.value, false);

        // Shiny 메시지 핸들러
        if (window.Shiny && window.Shiny.addCustomMessageHandler) {
            window.Shiny.addCustomMessageHandler('set-active-tab', (msg) => {
                if (msg && msg.id) setActive(msg.id, Boolean(msg.emit));
            });
        }

        // ✅ Shiny 기본 collapse 버튼 제거 (sidebar-toggle 제외)
        const sidebar = document.querySelector('.bslib-sidebar-layout > aside');
        if (sidebar) {
            const buttons = sidebar.querySelectorAll('button');
            buttons.forEach(btn => {
                if (btn.id !== 'sidebar-toggle') {
                    console.log('Removing button:', btn);
                    btn.remove();
                }
            });
        }
    }

    // 초기화 - 여러 시점에서 시도
    if (document.readyState !== 'loading') {
        initSidebar();
    } else {
        document.addEventListener('DOMContentLoaded', initSidebar);
    }
    
    document.addEventListener('shiny:connected', () => {
        console.log('Shiny connected');
        setTimeout(initSidebar, 100);
        setTimeout(initSidebar, 500);  // 추가 재시도
    });

    // ✅ 옵저버로 토글 버튼 감시
    const observer = new MutationObserver(() => {
        const toggleBtn = document.getElementById('sidebar-toggle');
        if (toggleBtn && toggleBtn.dataset.bound !== 'true') {
            console.log('Toggle button detected by observer');
            initSidebar();
        }
    });
    
    if (document.body) {
        observer.observe(document.body, { childList: true, subtree: true });
    }
})();
</script>
"""

# -------------------------------------------------------------
# 사이드바 UI
# -------------------------------------------------------------
def _nav_item(tab):
    classes = ["sidebar-nav-item"]
    if tab["id"] == DEFAULT_TAB: 
        classes.append("active")
    return ui.div(
        ui.tags.i(class_=tab["icon"]), 
        ui.span(tab["label"]),
        class_=" ".join(classes), 
        **{"data-tab": tab["id"]}
    )

sidebar = ui.sidebar(
    ui.div(ui.input_text("active_tab", None, value=DEFAULT_TAB), style="display:none;"),
    ui.div(
        ui.div(
            ui.span("Casting Process"), 
            ui.span("실시간 대시보드"), 
            class_="sidebar-title"
        ),
        ui.tags.button(
            ui.tags.i(class_="fa-solid fa-chevron-left"),
            id="sidebar-toggle",
            type="button",
        ),
        class_="sidebar-header",
    ),
    ui.div(*(_nav_item(tab) for tab in TAB_DEFINITIONS), id="sidebar-nav"),
    class_="sidebar-shell",
)

# -------------------------------------------------------------
# 전체 UI
# -------------------------------------------------------------
app_ui = ui.page_fluid(
    ui.HTML(app_assets),
    ui.div(
        ui.div(
            ui.page_sidebar(
                sidebar,
                ui.div(
                    ui.output_ui("active_tab_content"), 
                    class_="main-scroll-container"
                ),
                class_="dashboard-page",
                fillable=True,
            ),
            class_="inner-container",
        ),
        class_="outer-container",
    ),
)

# -------------------------------------------------------------
# 서버
# -------------------------------------------------------------
def server(input, output, session):
    last_index = reactive.Value(0)
    
    @reactive.effect
    def _global_auto_update():
        reactive.invalidate_later(streamer.interval_sec)
        if streamer.is_running:
            current_idx = streamer.get_last_update_time()
            if current_idx != last_index.get():
                last_index.set(current_idx)
                shared_df.set(streamer.get_current_data())
                streaming_active.set(True)
        else:
            streaming_active.set(False)
    
    @render.ui
    def active_tab_content():
        return TAB_CONTENT.get(input.active_tab() or DEFAULT_TAB, TAB_CONTENT[DEFAULT_TAB])

    tab1.tab_server(input, output, session, streamer, shared_df, streaming_active)
    tab2.tab_server(input, output, session, streamer, shared_df, streaming_active)
    tab3.tab_server(input, output, session, streamer, shared_df, streaming_active)

static_path = Path(__file__).parent / "data" / "png"
app = App(app_ui, server, static_assets=str(static_path))