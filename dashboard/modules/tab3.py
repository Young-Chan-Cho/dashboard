from shiny import ui, render, reactive
import pandas as pd

tab_ui = ui.page_fluid(
    ui.div(
        # 헤더
        ui.div(
            ui.h2(
                ui.HTML('<i class="fa-solid fa-chart-line"></i>'),
                "데이터 분석가",
            ),
            ui.p("고급 데이터 분석 및 시각화"),
            class_="tab-header",
        ),
        
        ui.div(class_="divider"),
        
        # 제어 버튼
        ui.div(
            ui.div(
                ui.input_action_button(
                    "tab3_start_btn", 
                    ui.HTML('<i class="fa-solid fa-play"></i> 시작'),
                    class_="btn-enhanced btn-start w-100"
                ),
                class_="col-12 col-md-4",
            ),
            ui.div(
                ui.input_action_button(
                    "tab3_stop_btn", 
                    ui.HTML('<i class="fa-solid fa-pause"></i> 정지'),
                    class_="btn-enhanced btn-stop w-100"
                ),
                class_="col-12 col-md-4",
            ),
            ui.div(
                ui.input_action_button(
                    "tab3_reset_btn", 
                    ui.HTML('<i class="fa-solid fa-rotate-right"></i> 리셋'),
                    class_="btn-enhanced btn-reset w-100"
                ),
                class_="col-12 col-md-4",
            ),
            class_="row control-buttons",
        ),
        
        # 진행 상태
        ui.div(
            ui.output_ui("tab3_progress_text"),
            class_="progress-card",
        ),
        
        # DataGrid
        ui.div(
            ui.div(
                ui.HTML('<i class="fa-solid fa-table"></i>'),
                "실시간 데이터 (최근 10행)",
                class_="datagrid-header",
            ),
            ui.output_data_frame("tab3_table_realtime"),
            class_="datagrid-container",
        ),
        
        class_="main-content-card tab-analyst",  # ✅ tab-analyst 클래스 (보라색 테마)
    ),
)

def tab_server(input, output, session, streamer, shared_df, streaming_active):

    @reactive.effect
    @reactive.event(input.tab3_start_btn)
    def _on_start():
        streamer.start_stream()
        streaming_active.set(True)

    @reactive.effect
    @reactive.event(input.tab3_stop_btn)
    def _on_stop():
        streamer.stop_stream()
        streaming_active.set(False)

    @reactive.effect
    @reactive.event(input.tab3_reset_btn)
    def _on_reset():
        streamer.reset_stream()
        shared_df.set(pd.DataFrame())
        streaming_active.set(False)

    @output
    @render.ui
    def tab3_progress_text():
        status = streaming_active.get()
        _ = shared_df.get()
        
        if status:
            icon = '<i class="fa-solid fa-circle-play"></i>'
            status_text = "진행 중"
        else:
            icon = '<i class="fa-solid fa-circle-pause"></i>'
            status_text = "정지"
        
        progress = streamer.progress()
        
        return ui.div(
            ui.HTML(
                f'{icon} 상태: {status_text} | 진행률: {progress:.1f}%'
            ),
            class_="progress-text",
        )

    @output
    @render.data_frame
    def tab3_table_realtime():
        df = shared_df.get()
        
        # 데이터가 없을 때
        if df.empty:
            empty_df = pd.DataFrame({
                "메시지": ["⏳ 데이터를 불러오는 중..."] + [""] * 9
            })
            return render.DataGrid(
                empty_df,
                height="500px",
                width="100%",
                filters=False,
                row_selection_mode="none",
            )
        
        # 최근 10행 추출
        result = df.tail(10).drop(columns=['line', 'name', 'mold_name'], errors='ignore').copy()
        
        # 10행 미만이면 빈 행으로 채우기
        if len(result) < 10:
            padding_rows = 10 - len(result)
            padding = pd.DataFrame(
                [[None] * len(result.columns)] * padding_rows,
                columns=result.columns
            )
            result = pd.concat([result, padding], ignore_index=True)
        
        return render.DataGrid(
            result,
            height="500px",
            width="100%",
            filters=False,
            row_selection_mode="none",
        )