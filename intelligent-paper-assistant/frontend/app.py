# frontend/app.py
import streamlit as st
import requests
import json
import time
import os


# 页面配置
st.set_page_config(
    page_title="智能学术论文助手",
    page_icon="📚",
    layout="wide"
)

# 初始化session state
if 'api_url' not in st.session_state:
    st.session_state.api_url = "http://localhost:8000"
if 'format_result' not in st.session_state:
    st.session_state.format_result = None
if 'generated_abstract' not in st.session_state:
    st.session_state.generated_abstract = None
if 'translated_text' not in st.session_state:
    st.session_state.translated_text = None
if 'paper_content' not in st.session_state:
    st.session_state.paper_content = ""
# 保存上次使用的模式，用于检测模式切换
if 'last_check_mode' not in st.session_state:
    st.session_state.last_check_mode = None
if 'last_abstract_mode' not in st.session_state:
    st.session_state.last_abstract_mode = None
if 'last_abstract_language' not in st.session_state:
    st.session_state.last_abstract_language = None
if 'last_translate_mode' not in st.session_state:
    st.session_state.last_translate_mode = None
if 'last_translate_target' not in st.session_state:
    st.session_state.last_translate_target = None

# 侧边栏
with st.sidebar:
    st.title("📚 智能论文助手")
    st.markdown("---")

    st.subheader("系统状态")

    # 检查后端连接
    try:
        response = requests.get(f"{st.session_state.api_url}/", timeout=2)
        if response.status_code == 200:
            data = response.json()
            mode = data.get('mode', '未知')
            if mode == '真实API模式':
                st.success("✅ 后端服务正常 (真实API模式)")
            elif mode == '模拟模式':
                st.warning("🔄 后端服务正常 (模拟模式)")
            else:
                st.success("✅ 后端服务正常")
        else:
            st.error("❌ 后端服务异常")
    except Exception as e:
        st.error(f"❌ 后端服务未启动: {str(e)[:50]}")
        st.info("请先启动后端服务：")
        st.code("uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")

    st.markdown("---")
    st.subheader("功能导航")
    page = st.radio(
        "选择功能：",
        ["首页", "论文格式检查", "摘要生成", "中英翻译", "关于"]
    )


    st.markdown("---")
    st.caption("版本: 1.0.0 | 智能论文助手系统")

# 主页面
if page == "首页":
    st.title("🤖 智能学术论文助手系统")
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🎯 系统功能")
        st.markdown("""
        - **📄 论文格式检查**：自动检查论文格式规范
        - **📝 智能摘要生成**：根据论文内容生成摘要
        - **🌐 中英互译**：学术论文中英文翻译
        - **🔍 参考文献整理**：自动整理参考文献格式
        - **💾 报告导出**：生成格式检查报告
        """)

        st.subheader("📁 支持格式")
        st.markdown("""
        - Microsoft Word (.docx)
        - PDF文档 (.pdf)
        - 纯文本 (.txt)
        """)

    with col2:
        st.subheader("🚀 快速开始")

        st.info("""
        **使用步骤：**
        1. 确保后端服务已启动
        2. 在左侧选择功能
        3. 上传论文文档或输入内容
        4. 获取智能分析结果
        """)

        if st.button("🚀 启动后端服务", type="primary"):
            st.code("uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
            st.success("请在另一个终端运行以上命令")

        st.markdown("---")
        st.subheader("🔧 系统状态")

        # 实时检查系统状态
        status_col1, status_col2 = st.columns(2)
        with status_col1:
            try:
                health_resp = requests.get(f"{st.session_state.api_url}/health", timeout=2)
                if health_resp.status_code == 200:
                    st.success("✅ 后端健康")
                else:
                    st.error("❌ 后端异常")
            except:
                st.error("❌ 后端未启动")

        with status_col2:
            try:
                root_resp = requests.get(f"{st.session_state.api_url}/", timeout=2)
                if root_resp.status_code == 200:
                    st.success("✅ API可用")
                else:
                    st.error("❌ API异常")
            except:
                st.error("❌ API不可用")

    st.markdown("---")
    st.subheader("📊 系统架构")

    # 显示系统架构说明
    with st.expander("🔍 查看详细系统架构"):
        st.markdown("""
        ### 系统架构图

        ```
        ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
        │   前端界面        │────▶│    API服务      │────▶│    大模型服务     │
        │  (Streamlit)    │     │   (FastAPI)     │     │   (OpenAI等)    │
        └─────────────────┘     └─────────────────┘     └─────────────────┘
                │                       │                       │
                ▼                       ▼                       ▼
        ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
        │   用户交互       │    │   文档解析        │     │   智能分析       │
        │   与展示         │    │   与处理         │     │   与生成         │
        └─────────────────┘    └─────────────────┘    └─────────────────┘
        ```

        ### 技术栈
        - **前端**: Streamlit
        - **后端**: FastAPI + Uvicorn
        - **AI模型**: OpenAI GPT / 模拟引擎
        - **文档处理**: python-docx, PyPDF2, pdfplumber
        - **数据格式**: JSON, DOCX, PDF, TXT
        """)

elif page == "论文格式检查":
    st.header("📄 论文格式检查")

    col1, col2 = st.columns([2, 3])

    with col1:
        st.subheader("1. 上传论文")

        uploaded_file = st.file_uploader(
            "选择论文文件",
            type=['docx', 'pdf', 'txt'],
            help="支持Word文档(.docx)、PDF(.pdf)和纯文本(.txt)格式"
        )

        if uploaded_file is not None:
            # 显示文件信息
            file_info_col1, file_info_col2 = st.columns(2)
            with file_info_col1:
                st.info(f"📄 {uploaded_file.name}")
            with file_info_col2:
                file_size_kb = uploaded_file.size / 1024
                st.info(f"📊 {file_size_kb:.1f} KB")

            # 文件类型识别
            if uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                st.success("✅ 检测到Word文档")
            elif uploaded_file.type == "application/pdf":
                st.success("✅ 检测到PDF文档")
            elif uploaded_file.type == "text/plain":
                st.success("✅ 检测到文本文件")
            else:
                st.warning("⚠️ 未知文件类型")

        # 格式检查选项
        st.subheader("2. 检查选项")
        
        check_thoroughness = st.select_slider(
            "检查详细程度",
            options=["快速检查", "标准检查", "详细检查"],
            value="标准检查"
        )

        if st.button("🔍 开始格式检查", type="primary", use_container_width=True):
            if uploaded_file is not None:
                # 检查模式是否改变，如果改变则执行"重新检查"的逻辑（清除结果）
                if (st.session_state.last_check_mode is not None and 
                    st.session_state.last_check_mode != check_thoroughness):
                    # 执行重新检查的逻辑：清除结果（相当于点击了"重新检查"按钮）
                    st.session_state.format_result = None
                st.session_state.last_check_mode = check_thoroughness
                
                with st.spinner("正在分析论文格式，请稍候..."):
                    try:
                        # 准备文件上传
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                        # 调用后端API
                        response = requests.post(
                            f"{st.session_state.api_url}/api/check-format",
                            files=files,
                            params={"check_mode": check_thoroughness},
                            timeout=30
                        )

                        if response.status_code == 200:
                            result = response.json()
                            st.session_state.format_result = {
                                "overall_score": result.get("overall_score", 0),
                                "issues": result.get("issues", []),
                                "suggestions": result.get("suggestions", []),
                                "section_count": result.get("section_count", 0),
                                "word_count": result.get("word_count", 0),
                                "filename": uploaded_file.name,
                                "mode": result.get("mode", "standard")
                            }
                            st.success(f"✅ 分析完成！")
                        else:
                            st.error(f"❌ 分析失败: {response.text}")

                    except requests.exceptions.Timeout:
                        st.error("⏱️ 请求超时，请稍后重试")
                    except requests.exceptions.ConnectionError:
                        st.error("🔌 连接失败，请检查后端服务")
                    except Exception as e:
                        st.error(f"❌ 发生错误: {str(e)}")
            else:
                st.warning("请先上传论文文件")

    with col2:
        st.subheader("3. 检查结果")

        # 显示标准格式检查结果
        if st.session_state.format_result is not None:
            result = st.session_state.format_result
            # 显示检查模式
            mode_display = {
                "fast": "快速检查",
                "standard": "标准检查",
                "detailed": "详细检查"
            }.get(result.get('mode', 'standard'), result.get('mode', 'standard'))

            st.caption(f"🔍 检查模式: {mode_display}")
            if result.get('note'):
                st.caption(f"📝 {result.get('note')}")
            # 显示总体评分
            score = result['overall_score']
            st.metric("📊 格式评分", f"{score}/100")

            # 彩色进度条
            if score >= 80:
                st.progress(score / 100)
                st.success("✅ 格式良好")
            elif score >= 60:
                st.progress(score / 100)
                st.warning("⚠️ 格式一般，需要改进")
            else:
                st.progress(score / 100)
                st.error("❌ 格式较差，需要大幅改进")

            # 显示统计信息
            stat_col1, stat_col2, stat_col3 = st.columns(3)
            with stat_col1:
                st.metric("📝 总字数", f"{result.get('word_count', 0)}")
            with stat_col2:
                st.metric("📑 章节数", f"{result.get('section_count', 0)}")
            with stat_col3:
                st.metric("⚠️ 发现问题", f"{len(result.get('issues', []))}")

            # 显示问题列表
            if result.get('issues'):
                st.subheader("📋 发现的问题")
                for i, issue in enumerate(result['issues'], 1):
                    with st.expander(f"问题 {i}: {issue[:50]}..."):
                        st.error(f"**问题描述:** {issue}")
                        if i - 1 < len(result['suggestions']):
                            st.info(f"**改进建议:** {result['suggestions'][i - 1]}")

            # 导出功能
            st.subheader("💾 导出结果")
            export_col1, export_col2 = st.columns(2)

            with export_col1:
                if st.button("📥 导出JSON报告", use_container_width=True):
                    report_json = json.dumps(result, ensure_ascii=False, indent=2)
                    st.download_button(
                        label="点击下载JSON文件",
                        data=report_json,
                        file_name=f"format_report_{result.get('filename', 'unknown')}.json",
                        mime="application/json",
                        use_container_width=True
                    )

            with export_col2:
                if st.button("📋 复制到剪贴板", use_container_width=True):
                    report_text = f"格式检查报告\n"
                    report_text += f"文件: {result.get('filename', '未知')}\n"
                    report_text += f"评分: {score}/100\n"
                    report_text += f"问题数量: {len(result.get('issues', []))}\n"
                    report_text += "具体问题:\n"
                    for i, issue in enumerate(result.get('issues', []), 1):
                        report_text += f"{i}. {issue}\n"
                    st.code(report_text)
                    st.success("✅ 报告内容已准备好，请手动复制")
        else:
            st.info("👈 请在左侧上传论文并开始检查")

elif page == "摘要生成":
    st.header("📝 摘要生成")

    col1, col2 = st.columns([2, 3])

    with col1:
        st.subheader("1. 输入论文内容")

        input_method = st.radio(
            "选择输入方式",
            ["📝 文本输入", "📁 文件上传"],
            horizontal=True
        )

        paper_content = ""

        if input_method == "📝 文本输入":
            # 清除文件上传相关的session state
            if 'uploaded_file_content' in st.session_state:
                del st.session_state.uploaded_file_content
            
            paper_content = st.text_area(
                "粘贴论文内容",
                height=300,
                placeholder="在这里粘贴您的论文内容...\n\n例如：\n本文研究了基于大模型的智能学术论文助手系统...",
                help="建议输入至少500字以获得更好的摘要效果",
                key="text_input_area"
            )

            if paper_content:
                char_count = len(paper_content)
                word_count = len(paper_content.split())
                st.caption(f"字符数: {char_count} | 词数: {word_count}")

        else:  # 文件上传
            uploaded_file = st.file_uploader(
                "上传论文文件",
                type=['txt', 'docx', 'pdf'],
                help="支持.txt、.docx和.pdf格式",
                key="abstract_file_uploader"
            )

            if uploaded_file is not None:
                try:
                    if uploaded_file.type == "text/plain":
                        paper_content = uploaded_file.getvalue().decode('utf-8')
                        st.session_state.uploaded_file_content = paper_content
                    else:
                        # 对于非文本文件，显示提示
                        st.warning("⚠️ 文件内容预览受限，将使用文件名作为上下文")
                        paper_content = f"文件: {uploaded_file.name}\n类型: {uploaded_file.type}\n大小: {uploaded_file.size}字节"
                        st.session_state.uploaded_file_content = paper_content

                    # 显示文件内容预览
                    preview_content = paper_content[:1000] + ("..." if len(paper_content) > 1000 else "")
                    st.text_area(
                        "文件内容预览",
                        value=preview_content,
                        height=200,
                        disabled=True,
                        key="file_preview_abstract"
                    )

                except Exception as e:
                    st.error(f"文件读取失败: {str(e)}")
                    paper_content = ""
                    if 'uploaded_file_content' in st.session_state:
                        del st.session_state.uploaded_file_content
            else:
                # 如果没有上传文件，清除预览内容
                if 'uploaded_file_content' in st.session_state:
                    del st.session_state.uploaded_file_content

        # 生成选项
        st.subheader("2. 生成选项")

        language = st.selectbox(
            "生成语言",
            ["中文", "英文", "中英双语"],
            help="选择摘要的语言"
        )

        abstract_length = st.select_slider(
            "摘要长度",
            options=["简洁", "适中", "详细"],
            value="适中"
        )

        if st.button("🚀 生成摘要", type="primary", use_container_width=True):
            if paper_content.strip():
                # 检查模式或语言是否改变，如果改变则执行"重新生成"的逻辑（清除结果）
                mode_changed = (st.session_state.last_abstract_mode is not None and 
                               (st.session_state.last_abstract_mode != abstract_length or 
                                st.session_state.last_abstract_language != language))
                
                if mode_changed:
                    # 执行重新生成的逻辑：清除结果（相当于点击了"重新生成"按钮）
                    st.session_state.generated_abstract = None
                    # 清除编辑状态
                    if 'editing_abstract' in st.session_state:
                        st.session_state.editing_abstract = False
                    # 更新摘要显示key的版本号，强制刷新预览
                    if 'abstract_display_version' not in st.session_state:
                        st.session_state.abstract_display_version = 0
                    st.session_state.abstract_display_version += 1
                
                st.session_state.last_abstract_mode = abstract_length
                st.session_state.last_abstract_language = language
                
                with st.spinner("正在智能生成摘要，这可能需要一些时间..."):
                    try:
                        # 调用后端API，传递摘要模式参数
                        response = requests.post(
                            f"{st.session_state.api_url}/api/generate-abstract",
                            params={
                                "content": paper_content,
                                "language": language,
                                "abstract_mode": abstract_length
                            },
                            timeout=60
                        )

                        if response.status_code == 200:
                            result = response.json()
                            st.session_state.generated_abstract = result["abstract"]
                            
                            api_mode = result.get("api_mode", "simulation")
                            abstract_mode = result.get("abstract_mode", "standard")
                            
                            mode_display = {
                                "simple": "简洁模式",
                                "standard": "标准模式",
                                "detailed": "详细模式"
                            }.get(abstract_mode, "标准模式")

                            if api_mode == "real":
                                st.success(f"✨ 使用AI生成摘要完成！({mode_display})")
                            else:
                                st.info(f"🔄 使用模拟模式生成摘要({mode_display})")

                        else:
                            st.error(f"生成失败: {response.text}")

                    except requests.exceptions.Timeout:
                        st.error("⏱️ 生成超时，请稍后重试")
                    except Exception as e:
                        st.error(f"生成失败: {str(e)}")
            else:
                st.warning("请输入或上传论文内容")

    with col2:
        st.subheader("3. 生成的摘要")

        if st.session_state.generated_abstract is not None:
            abstract = st.session_state.generated_abstract

            # 显示摘要（使用动态key确保模式改变时能更新）
            display_version = st.session_state.get('abstract_display_version', 0)
            abstract_key = f"abstract_display_{st.session_state.last_abstract_mode}_{st.session_state.last_abstract_language}_{display_version}"
            st.text_area(
                "摘要内容",
                value=abstract,
                height=350,
                key=abstract_key
            )

            # 摘要统计
            char_count = len(abstract)
            line_count = abstract.count('\n') + 1

            stat_col1, stat_col2 = st.columns(2)
            with stat_col1:
                st.metric("📝 字符数", char_count)
            with stat_col2:
                st.metric("📑 行数", line_count)

            # 操作按钮
            st.subheader("💾 操作选项")

            op_col1, op_col2, op_col3 = st.columns(3)

            with op_col1:
                if st.button("🔄 重新生成", use_container_width=True):
                    st.session_state.generated_abstract = None
                    st.rerun()

            with op_col2:
                if st.button("✏️ 编辑摘要", use_container_width=True):
                    st.session_state.editing_abstract = True

            with op_col3:
                st.download_button(
                    label="📥 下载摘要",
                    data=abstract,
                    file_name=f"abstract_{language}_{time.strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )

            # 如果正在编辑
            if st.session_state.get('editing_abstract', False):
                edited_abstract = st.text_area(
                    "编辑摘要内容",
                    value=abstract,
                    height=200,
                    key="abstract_editor"
                )

                if edited_abstract != abstract:
                    st.session_state.generated_abstract = edited_abstract
                    st.success("✅ 摘要已更新")

                if st.button("✅ 完成编辑", use_container_width=True):
                    st.session_state.editing_abstract = False
                    st.rerun()

        else:
            st.info("👈 请在左侧输入论文内容并生成摘要")

            # 显示示例摘要
            with st.expander("📋 查看摘要示例"):
                st.markdown("""
                **中文摘要示例：**
                ```
                本文研究了基于大语言模型的智能学术论文助手系统的设计与实现。通过分析现有学术写作工具的不足，结合自然语言处理和大语言模型技术，设计了一个集论文格式检查、摘要生成、中英翻译等功能于一体的智能系统。实验结果表明，该系统能够有效提高学术论文写作效率，规范论文格式，为研究人员提供便利的写作辅助工具。

                关键词：大语言模型；学术论文；智能助手；自然语言处理
                ```

                **英文摘要示例：**
                ```
                This paper studies the design and implementation of an intelligent academic paper assistant system based on large language models. By analyzing the shortcomings of existing academic writing tools and combining natural language processing and large language model technologies, an intelligent system integrating functions such as paper format checking, abstract generation, and Chinese-English translation is designed. Experimental results show that the system can effectively improve academic paper writing efficiency, standardize paper formats, and provide researchers with convenient writing assistance tools.

                Keywords: large language model; academic paper; intelligent assistant; natural language processing
                ```
                """)

elif page == "中英翻译":
    st.header("🌐 中英翻译")

    col1, col2 = st.columns([2, 3])

    with col1:
        st.subheader("1. 输入原文")

        source_text = st.text_area(
            "输入需要翻译的文本",
            height=250,
            placeholder="输入中文或英文文本...\n\n例如：\n本文研究了人工智能在医疗领域的应用。",
            help="支持学术论文、摘要、段落等文本翻译",
            key="translation_input"
        )

        if source_text:
            char_count = len(source_text)
            st.caption(f"字符数: {char_count}")

        # 翻译选项
        st.subheader("2. 翻译设置")

        target_lang = st.selectbox(
            "翻译方向",
            ["中文 → 英文", "英文 → 中文", "自动检测"],
            help="选择翻译的语言方向"
        )

        translate_mode = st.selectbox(
            "翻译模式",
            ["简洁翻译", "学术翻译", "通用翻译"],
            help="选择翻译模式：简洁-精炼表达，学术-专业规范，通用-自然流畅",
            index=1  # 默认选择学术翻译
        )

        if st.button("🔀 开始翻译", type="primary", use_container_width=True):
            if source_text.strip():
                # 确定目标语言
                if "中文 → 英文" in target_lang:
                    target = "英文"
                elif "英文 → 中文" in target_lang:
                    target = "中文"
                else:
                    # 简单语言检测
                    if any(char in source_text for char in '你好的是我在有'):
                        target = "英文"
                    else:
                        target = "中文"

                # 检查模式或目标语言是否改变，如果改变则执行"重新翻译"的逻辑（清除结果）
                mode_changed = (st.session_state.last_translate_mode is not None and 
                               (st.session_state.last_translate_mode != translate_mode or 
                                st.session_state.last_translate_target != target))
                
                if mode_changed:
                    # 执行重新翻译的逻辑：清除结果（相当于点击了"重新翻译"按钮）
                    st.session_state.translated_text = None
                    # 清除编辑状态
                    if 'editing_translation' in st.session_state:
                        st.session_state.editing_translation = False
                    # 更新翻译显示key的版本号，强制刷新预览
                    if 'translation_display_version' not in st.session_state:
                        st.session_state.translation_display_version = 0
                    st.session_state.translation_display_version += 1
                
                st.session_state.last_translate_mode = translate_mode
                st.session_state.last_translate_target = target
                # 保存原文到session_state，用于预览
                st.session_state.last_translation_source = source_text
                
                with st.spinner("正在翻译文本，请稍候..."):
                    try:
                        # 调用后端API
                        response = requests.post(
                            f"{st.session_state.api_url}/api/translate",
                            params={
                                "text": source_text,
                                "target_language": target,
                                "translate_mode": translate_mode
                            },
                            timeout=30
                        )

                        if response.status_code == 200:
                            result = response.json()
                            st.session_state.translated_text = result["translated"]
                            api_mode = result.get("api_mode", "simulation")
                            translate_mode_result = result.get("translate_mode", "academic")
                            
                            mode_display = {
                                "concise": "简洁翻译",
                                "academic": "学术翻译",
                                "general": "通用翻译"
                            }.get(translate_mode_result, "学术翻译")

                            if api_mode == "real":
                                st.success(f"✨ AI翻译完成！({mode_display})")
                            else:
                                st.info(f"🔄 使用模拟模式翻译({mode_display})")

                        else:
                            st.error(f"翻译失败: {response.text}")

                    except requests.exceptions.Timeout:
                        st.error("⏱️ 翻译超时，请稍后重试")
                    except Exception as e:
                        st.error(f"翻译失败: {str(e)}")
            else:
                st.warning("请输入需要翻译的文本")

    with col2:
        st.subheader("3. 翻译结果")

        if st.session_state.translated_text is not None:
            translated = st.session_state.translated_text

            # 显示翻译结果（使用动态key确保模式改变时能更新）
            display_version = st.session_state.get('translation_display_version', 0)
            translate_mode_display = st.session_state.get('last_translate_mode', '学术翻译')
            translation_key = f"translation_output_{translate_mode_display}_{display_version}"
            st.text_area(
                "翻译结果",
                value=translated,
                height=250,
                key=translation_key
            )
            
            # 显示当前使用的翻译模式
            current_mode = st.session_state.get('last_translate_mode', '学术翻译')
            st.caption(f"🔍 翻译模式: {current_mode}")

            # 对比查看
            with st.expander("📊 对比查看原文和译文"):
                compare_col1, compare_col2 = st.columns(2)

                # 从session_state获取原文
                original_text = st.session_state.get('last_translation_source', "")
                
                with compare_col1:
                    st.text_area(
                        "原文",
                        value=original_text[:500] + ("..." if len(original_text) > 500 else "") if original_text else "暂无原文",
                        height=150,
                        disabled=True,
                        key="original_text_preview"
                    )

                with compare_col2:
                    st.text_area(
                        "译文",
                        value=translated[:500] + ("..." if len(translated) > 500 else ""),
                        height=150,
                        disabled=True,
                        key="translated_text_preview"
                    )

            # 操作按钮
            st.subheader("💾 操作选项")

            op_col1, op_col2, op_col3 = st.columns(3)

            with op_col1:
                if st.button("🔄 重新翻译", use_container_width=True):
                    st.session_state.translated_text = None
                    st.rerun()

            with op_col2:
                if st.button("✏️ 编辑译文", use_container_width=True):
                    st.session_state.editing_translation = True

            with op_col3:
                st.download_button(
                    label="📥 下载译文",
                    data=translated,
                    file_name=f"translation_{time.strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )

            # 翻译质量反馈
            st.subheader("📈 翻译质量")
            translation_quality = st.slider(
                "请评价翻译质量",
                1, 5, 3,
                help="1分: 很差, 5分: 很好"
            )

            if st.button("📤 提交反馈", use_container_width=True):
                st.success(f"✅ 感谢您的评价 ({translation_quality}/5)")

        else:
            st.info("👈 请在左侧输入文本并开始翻译")

            # 显示翻译示例
            with st.expander("📋 查看翻译示例"):
                st.markdown("""
                **中文 → 英文示例：**
                ```
                原文: 本文研究了人工智能在医疗诊断中的应用。
                译文: This paper studies the application of artificial intelligence in medical diagnosis.
                ```

                **英文 → 中文示例：**
                ```
                原文: Machine learning algorithms have shown promising results in image recognition tasks.
                译文: 机器学习算法在图像识别任务中显示出有希望的结果。
                ```
                """)

elif page == "关于":
    st.header("📖 关于系统")

    st.markdown("""
    ## 智能学术论文助手系统

    ### 🎯 系统简介
    本系统是基于大语言模型的智能学术论文辅助工具，旨在帮助研究人员和学生提高论文写作效率和质量。系统集成了论文格式检查、智能摘要生成、中英翻译等功能，为用户提供一站式的论文写作辅助服务。

    ### 🚀 主要功能
    """)

    # 功能列表
    func_col1, func_col2, func_col3 = st.columns(3)

    with func_col1:
        st.markdown("""
        **📄 论文格式检查**
        - 自动检查格式规范
        - 识别格式问题
        - 提供改进建议
        - 生成检查报告
        """)

    with func_col2:
        st.markdown("""
        **📝 智能摘要生成**
        - 根据内容生成摘要
        - 支持多种语言
        - 可调节摘要长度
        - 智能关键词提取
        """)

    with func_col3:
        st.markdown("""
        **🌐 中英翻译**
        - 学术文本翻译
        - 保持学术风格
        - 支持双向翻译
        - 翻译质量评估
        """)

    st.markdown("""
    ### 🛠️ 技术架构
    """)

    tech_col1, tech_col2, tech_col3, tech_col4 = st.columns(4)

    with tech_col1:
        st.markdown("""
        **前端**
        - Streamlit
        - 响应式设计
        - 实时交互
        """)

    with tech_col2:
        st.markdown("""
        **后端**
        - FastAPI
        - Uvicorn
        - RESTful API
        """)

    with tech_col3:
        st.markdown("""
        **AI引擎**
        - OpenAI GPT
        - 模拟引擎
        - Prompt工程
        """)

    with tech_col4:
        st.markdown("""
        **文档处理**
        - python-docx
        - PyPDF2
        - pdfplumber
        """)

    st.markdown("""
    ### 📊 系统信息
    - **版本号**: 1.0.0
    - **开发状态**: 开发测试版
    - **最后更新**: 2025年12月  

    ### 👥 开发团队
    - **项目课程**: 软件工程项目
    - **团队规模**: 6人小组
    - **开发周期**: 4周

    ### 📚 使用说明
    1. 确保后端服务正常运行
    2. 根据需要选择功能模块
    3. 上传文档或输入文本内容
    4. 获取智能分析结果
    5. 导出或保存结果

    ### 🔧 系统要求
    - Python 3.8+
    - 4GB+ RAM
    - 网络连接（使用真实API时）
    - 现代Web浏览器

    ### ❓ 获取帮助
    如遇问题，请检查：
    1. 后端服务是否启动
    2. 网络连接是否正常
    3. 输入文件格式是否正确
    4. API密钥是否配置（如需使用真实AI）
    """)

# 页脚
st.markdown("---")
footer_col1, footer_col2, footer_col3 = st.columns(3)
with footer_col1:
    st.caption("© 2025 智能学术论文助手系统")
with footer_col2:
    st.caption("版本: v1.0.0")
with footer_col3:
    st.caption("状态: 运行中")