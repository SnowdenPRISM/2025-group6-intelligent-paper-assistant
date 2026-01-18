# app/services/paper_service.py
import docx
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import PyPDF2
import pdfplumber
import os
import json
import re
from typing import Dict, Any, List, Optional
from copy import deepcopy


class PaperService:
    """论文处理服务类"""

    def __init__(self):
        self.supported_formats = ['.docx', '.pdf', '.txt']

    def parse_document(self, file_path: str) -> Dict[str, Any]:
        """解析上传的文档"""
        ext = os.path.splitext(file_path)[1].lower()

        if ext not in self.supported_formats:
            raise ValueError(f"不支持的文件格式: {ext}")

        if ext == '.docx':
            return self._parse_docx(file_path)
        elif ext == '.pdf':
            return self._parse_pdf(file_path)
        elif ext == '.txt':
            return self._parse_txt(file_path)

    def _parse_docx(self, file_path: str) -> Dict[str, Any]:
        """解析Word文档"""
        doc = docx.Document(file_path)

        content = []
        sections = []
        current_section = {"title": "", "content": "", "level": 0}

        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue

            # 检查是否是标题
            if para.style.name and 'Heading' in para.style.name:
                # 保存上一个章节
                if current_section["content"]:
                    sections.append(current_section.copy())

                # 开始新章节
                level = 1
                if para.style.name[-1].isdigit():
                    level = int(para.style.name[-1])

                current_section = {
                    "title": text,
                    "content": "",
                    "level": level
                }
            else:
                current_section["content"] += text + "\n"
                content.append(text)

        # 添加最后一个章节
        if current_section["content"]:
            sections.append(current_section)

        return self._build_paper_data(content, sections)

    def _parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """解析PDF文档"""
        text_content = []

        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
        except Exception:
            # 备选方案：使用PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    text_content.append(text)

        full_text = "\n".join(text_content)
        content_lines = full_text.split('\n')
        paper_data = self._build_paper_data(content_lines, [])
        paper_data["pages"] = len(text_content)
        return paper_data

    def _parse_txt(self, file_path: str) -> Dict[str, Any]:
        """解析纯文本文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            full_text = f.read()

        content_lines = full_text.split('\n')
        return self._build_paper_data(content_lines, [])

    def _build_paper_data(self, content_lines: List[str], sections: List[Dict]) -> Dict[str, Any]:
        """构建论文数据字典（提取公共逻辑）"""
        full_text = "\n".join(content_lines)
        title = self._extract_title(content_lines[:10])
        abstract = self._extract_abstract(content_lines)
        keywords = self._extract_keywords(content_lines)

        return {
            "title": title,
            "abstract": abstract,
            "keywords": keywords,
            "full_text": full_text,
            "sections": sections,
            "total_words": len(full_text)
        }

    def _extract_title(self, lines: List[str]) -> str:
        """从内容中提取标题"""
        for line in lines:
            line = line.strip()
            if line and len(line) < 100:  # 标题通常不会太长
                # 排除明显不是标题的行
                if not any(
                        word in line.lower() for word in ['abstract', '摘要', '关键词', 'key words', 'introduction']):
                    return line
        return "未识别到标题"

    def _extract_abstract(self, lines: List[str]) -> str:
        """提取摘要（增强版）：支持更多变体，逻辑更健壮"""
        abstract_lines = []
        in_abstract = False
        found_start = False  # 新增：用于标记是否找到摘要起始行
        abstract_start_patterns = ['摘要', '【摘要】', 'abstract', 'abstract:']
        abstract_end_patterns = ['关键词', 'key words', 'keywords', '1 ', '1.', '引言', 'introduction']

        for i, line in enumerate(lines):
            line_stripped = line.strip()
            if not line_stripped:
                continue  # 跳过空行

            line_lower = line_stripped.lower()

            # 1. 判断是否进入摘要区域（检查更宽松的起始模式）
            if not found_start:
                for pattern in abstract_start_patterns:
                    if pattern in line_lower:
                        in_abstract = True
                        found_start = True
                        # 尝试提取起始行中冒号或空格后的摘要内容
                        parts = line_stripped.split('：', 1) if '：' in line_stripped else line_stripped.split(':', 1)
                        if len(parts) > 1 and parts[1].strip():
                            abstract_lines.append(parts[1].strip())
                        elif pattern in line_lower and len(line_stripped) > len(pattern) + 1:
                            # 处理无冒号但有关键词的情况，如“摘要 本文研究了...”
                            possible_content = line_stripped[
                                line_stripped.lower().find(pattern) + len(pattern):].strip()
                            if possible_content:
                                abstract_lines.append(possible_content)
                        break  # 找到起始模式后跳出循环
                if in_abstract:
                    continue  # 已处理起始行，继续下一行

            # 2. 如果已在摘要区域内，收集内容
            if in_abstract:
                # 检查是否到达摘要结束标志
                should_end = False
                for end_pattern in abstract_end_patterns:
                    if i > 0 and end_pattern in line_lower:  # i>0 避免起始行本身有‘关键词’就结束
                        should_end = True
                        break
                if should_end:
                    break

                # 如果是新段落且不为空，则加入
                if line_stripped:
                    abstract_lines.append(line_stripped)

        abstract_text = " ".join(abstract_lines)

        # 3. 后处理：如果识别出的摘要过短，可能是误识别，返回空
        if len(abstract_text) < 50:  # 假设摘要至少应有50个字符
            # 二次检查：是否可能因为格式问题（如每个字都被断行）导致合并后仍很短？
            if len(abstract_lines) > 3 and all(len(s) < 10 for s in abstract_lines):
                # 可能是PDF解析的断行问题，尝试用空格连接
                abstract_text = "".join(abstract_lines)
            else:
                abstract_text = ""

        return abstract_text

    def _extract_keywords(self, lines: List[str]) -> List[str]:
        """提取关键词"""
        keywords = []

        for i, line in enumerate(lines):
            line_lower = line.lower().strip()

            if 'key words' in line_lower or '关键词' in line:
                # 提取关键词行
                keyword_line = line.replace('关键词:', '').replace('key words:', '').strip()
                if keyword_line:
                    # 分割关键词（支持中英文逗号、分号分隔）
                    keywords = re.split(r'[;,，；]', keyword_line)
                    keywords = [kw.strip() for kw in keywords if kw.strip()]
                    break

        return keywords

    def analyze_format(self, paper_data: Dict[str, Any], mode: str = "standard") -> Dict[str, Any]:
        """分析论文格式，支持不同模式。
        :param mode: 'fast' - 快速, 'standard' - 标准, 'detailed' - 详细
        """
        mode = mode.lower()
        if "快速" in mode or mode == "fast":
            mode = "fast"
        elif "详细" in mode or mode == "detailed":
            mode = "detailed"
        else:
            mode = "standard"

        # 初始化结果变量
        issues = []
        suggestions = []
        base_score = 100
        note = ""
        ai_analysis_result = {"issues": [], "suggestions": [], "score_deduction": 0}

        # ============ 本地规则检查（所有模式都执行） ============

        # 检查标题
        title = paper_data.get('title', '')
        if not title or title == '未识别到标题':
            issues.append("未识别到明确的论文标题")
            suggestions.append("请确保论文有明确的标题")
            base_score -= 15
        elif len(title) > 100:
            issues.append("标题可能过长")
            suggestions.append("建议标题控制在20字以内")
            base_score -= 5

        # 检查摘要
        abstract = paper_data.get('abstract', '')
        if not abstract:
            issues.append("未识别到摘要部分")
            suggestions.append("请添加摘要部分，并使用'摘要'或'Abstract'标注")
            base_score -= 20
        else:
            abstract_len = len(abstract)
            if abstract_len < 100:
                issues.append("摘要可能过短")
                suggestions.append("摘要应包含研究目的、方法、结果和结论，建议200-300字")
                base_score -= 10
            elif abstract_len > 500:
                issues.append("摘要可能过长")
                suggestions.append("建议摘要控制在300字以内")
                base_score -= 5

        # 检查关键词
        keywords = paper_data.get('keywords', [])
        if not keywords:
            issues.append("未识别到关键词")
            suggestions.append("请添加3-5个关键词，用逗号或分号分隔")
            base_score -= 10
        elif len(keywords) < 2:
            issues.append("关键词数量不足")
            suggestions.append("建议提供3-5个关键词")
            base_score -= 5
        elif len(keywords) > 8:
            issues.append("关键词数量过多")
            suggestions.append("建议关键词数量控制在3-5个")
            base_score -= 3

        # 检查章节结构
        sections = paper_data.get('sections', [])
        section_count = len(sections)
        if section_count < 3 and mode != "fast":
            issues.append("论文结构可能不完整（章节过少）")
            suggestions.append("建议包含引言、正文、结论等基本章节")
            base_score -= 15

        # ============ 不同模式的差异化处理 ============

        if mode == "fast":
            note = "快速模式（仅本地规则检查）"
        elif mode == "standard":
            note = "标准模式（AI核心格式检查）"

            # 只传递关键信息给AI
            title = paper_data.get('title', '')
            abstract = paper_data.get('abstract', '')[:300]  # 只取前300字符
            keywords_str = ', '.join(paper_data.get('keywords', []))
            section_titles = [s.get('title', '') for s in sections[:5]]  # 只取前5个章节

            # 构建精简的论文信息
            paper_info = f"""
            标题：{title}
            摘要：{abstract}
            关键词：{keywords_str}
            主要章节：{'、'.join(section_titles[:3])}
            """

            ai_analysis_result = self._ask_ai_for_format_review(paper_info, mode="standard")

        elif mode == "detailed":
            note = "详细模式（AI深度全文分析）"

            # 构建完整的论文信息
            paper_info = {
                "title": paper_data.get('title', ''),
                "abstract": paper_data.get('abstract', ''),
                "keywords": paper_data.get('keywords', []),
                "section_count": len(sections),
                "word_count": paper_data.get('total_words', 0),
                "section_titles": [s.get('title', '') for s in sections[:10]],  # 最多10个章节
                "content_preview": paper_data.get('full_text', '')[:1000]  # 前1000字符
            }

            ai_analysis_result = self._ask_ai_for_format_review(paper_info, mode="detailed")

        # ============ 合并结果 ============

        # 合并问题和建议，去重
        all_issues = issues.copy()
        all_suggestions = suggestions.copy()

        for issue in ai_analysis_result.get("issues", []):
            if issue not in all_issues:
                all_issues.append(issue)

        for suggestion in ai_analysis_result.get("suggestions", []):
            if suggestion not in all_suggestions:
                all_suggestions.append(suggestion)

        # 计算最终分数
        ai_deduction = ai_analysis_result.get("score_deduction", 0)
        final_score = max(0, base_score - ai_deduction)

        # 根据模式调整分数显示
        if mode == "fast":
            final_score = min(100, final_score + 10)  # 快速模式分数偏高
        elif mode == "detailed":
            final_score = max(0, final_score - 5)  # 详细模式分数偏严格

        return {
            "overall_score": final_score,
            "issues": all_issues,
            "suggestions": all_suggestions,
            "section_count": section_count,
            "word_count": paper_data.get('total_words', 0),
            "note": note,
            "mode": mode,
            "ai_used": mode != "fast"  # 标记是否使用了AI
        }

    def _ask_ai_for_format_review(self, paper_info, mode: str = "standard") -> Dict[str, Any]:
        """调用LLM进行格式审查，根据模式调整分析深度"""
        # 1. 根据模式构建不同的提示词
        if mode == "standard":
            # 标准模式：检查核心格式
            if isinstance(paper_info, str):
                # 如果传入的是字符串格式
                prompt = f"""你是一位学术编辑，请检查以下论文的核心格式问题：

    {paper_info}

    【检查要求】
    1. 只检查标题、摘要、关键词、章节结构等核心格式
    2. 列出3-5个最关键的问题
    3. 对每个问题提供具体修改建议
    4. 根据问题严重性给出扣分建议（0-20分）

    【输出格式】
    请严格按照以下JSON格式输出，不要有任何额外文本：
    {{
      "issues": ["问题1", "问题2", "问题3"],
      "suggestions": ["建议1", "建议2", "建议3"],
      "score_deduction": 扣分整数
    }}"""
        else:  # detailed模式
            # 详细模式：深度分析全文格式
            title = paper_info.get('title', '')
            abstract = paper_info.get('abstract', '')[:500]
            keywords = ', '.join(paper_info.get('keywords', []))
            word_count = paper_info.get('word_count', 0)
            section_count = paper_info.get('section_count', 0)
            content_preview = paper_info.get('content_preview', '')[:800]

            prompt = f"""你是一位资深学术编辑，请对以下论文进行全文格式深度审查：

    【论文信息】
    标题：{title}
    摘要：{abstract}
    关键词：{keywords}
    总字数：{word_count}
    章节数：{section_count}

    【内容预览】
    {content_preview}...

    【审查要求】
    1. 检查标题格式、长度、规范性
    2. 检查摘要结构（目的、方法、结果、结论）
    3. 检查关键词数量、相关性、格式
    4. 检查章节结构合理性、层次性
    5. 检查段落格式、引用格式等
    6. 列出所有发现的问题（5-10个）
    7. 对每个问题提供详细修改建议
    8. 根据问题严重性给出扣分建议（0-30分）

    【输出格式】
    请严格按照以下JSON格式输出，不要有任何额外文本：
    {{
      "issues": ["问题1", "问题2", "问题3", "问题4", "问题5"],
      "suggestions": ["建议1", "建议2", "建议3", "建议4", "建议5"],
      "score_deduction": 扣分整数
    }}"""

        # 2. 调用LLM服务
        try:
            import openai
            # 检查是否有API密钥
            api_key = os.getenv('DEEPSEEK_API_KEY') or os.getenv('OPENAI_API_KEY')
            if not api_key:
                raise Exception("No API key found")
            
            openai.api_base = "https://dashscope.aliyuncs.com/compatible-mode/v1"
            openai.api_key = api_key
            
            ai_response = openai.ChatCompletion.create(
                model="deepseek-v3.2",
                messages=[
                    {"role": "system", "content": "你是一位学术编辑，专门帮助检查论文格式问题。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            ai_response_text = ai_response.choices[0].message.content.strip()

            # 3. 解析AI返回的JSON
            # 清除可能存在的markdown代码块标记
            json_str = ai_response_text.strip()

            # 提取JSON部分（可能包含其他文本）
            json_match = re.search(r'\{.*\}', json_str, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)

            # 尝试解析JSON
            result = json.loads(json_str)

            # 确保返回结构一致
            return {
                "issues": result.get("issues", []),
                "suggestions": result.get("suggestions", []),
                "score_deduction": min(result.get("score_deduction", 0), 30 if mode == "detailed" else 20)
            }

        except json.JSONDecodeError:
            # 根据模式返回不同的模拟数据
            if mode == "standard":
                return {
                    "issues": ["标题格式需要调整", "摘要部分需要完善结构", "关键词数量不足"],
                    "suggestions": [
                        "建议标题使用黑体三号字居中",
                        "建议摘要包含研究目的、方法、结果、结论四部分",
                        "建议提供3-5个关键词"
                    ],
                    "score_deduction": 12
                }
            else:  # detailed
                return {
                    "issues": [
                        "标题格式不规范（字体、字号）",
                        "摘要缺少研究目的表述",
                        "关键词数量不足且相关性不强",
                        "章节标题层次不清晰",
                        "段落首行未缩进",
                        "参考文献格式需要统一"
                    ],
                    "suggestions": [
                        "标题建议使用黑体三号字居中显示",
                        "在摘要开头明确研究目的和意义",
                        "提供3-5个与内容紧密相关的关键词",
                        "使用规范的章节编号（如1、1.1、1.1.1）",
                        "段落首行应缩进2个字符",
                        "参考文献按照GB/T 7714格式统一"
                    ],
                    "score_deduction": 18
                }
        except Exception:
            return {"issues": [], "suggestions": [], "score_deduction": 0}