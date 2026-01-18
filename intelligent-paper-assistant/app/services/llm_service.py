import openai
import os
from typing import Literal


class LLMService:
    """大语言模型服务类"""

    def __init__(self, use_real_api: bool = False):
        self.use_real_api = use_real_api

        if self.use_real_api:
            api_key = os.getenv('DEEPSEEK_API_KEY') or os.getenv('OPENAI_API_KEY')
            if api_key:
                openai.api_base = "https://dashscope.aliyuncs.com/compatible-mode/v1"
                openai.api_key = api_key
            else:
                self.use_real_api = False

    def generate_abstract(
        self,
        paper_content: str,
        language: str = "中文",
        mode: Literal["simple", "standard", "detailed"] = "standard"
    ) -> str:
        """生成论文摘要
        
        Args:
            paper_content: 论文内容
            language: 生成语言（中文/英文/中英双语）
            mode: 摘要模式（simple-简单, standard-标准, detailed-详细）
        """
        if mode == "simple":
            return self.generate_simple_abstract(paper_content, language)
        elif mode == "detailed":
            return self.generate_detailed_abstract(paper_content, language)
        else:
            return self.generate_standard_abstract(paper_content, language)

    def generate_simple_abstract(self, paper_content: str, language: str = "中文") -> str:
        """生成简单摘要（简洁模式：100-150字，只包含核心要点）"""
        if not self.use_real_api:
            return self._mock_generate_simple_abstract(paper_content, language)

        try:
            prompt = self._create_simple_abstract_prompt(paper_content, language)
            response = self._call_api(prompt, max_tokens=300, temperature=0.6)
            return response.strip()
        except Exception as e:
            return self._mock_generate_simple_abstract(paper_content, language)

    def generate_standard_abstract(self, paper_content: str, language: str = "中文") -> str:
        """生成标准摘要（标准模式：200-300字，包含目的、方法、结果、结论）"""
        if not self.use_real_api:
            return self._mock_generate_standard_abstract(paper_content, language)

        try:
            prompt = self._create_standard_abstract_prompt(paper_content, language)
            response = self._call_api(prompt, max_tokens=500, temperature=0.7)
            return response.strip()
        except Exception as e:
            return self._mock_generate_standard_abstract(paper_content, language)

    def generate_detailed_abstract(self, paper_content: str, language: str = "中文") -> str:
        """生成详细摘要（详细模式：400-500字，包含详细的方法描述、结果分析和结论）"""
        if not self.use_real_api:
            return self._mock_generate_detailed_abstract(paper_content, language)

        try:
            prompt = self._create_detailed_abstract_prompt(paper_content, language)
            response = self._call_api(prompt, max_tokens=800, temperature=0.7)
            return response.strip()
        except Exception as e:
            return self._mock_generate_detailed_abstract(paper_content, language)

    def _call_api(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7) -> str:
        """调用API的通用方法"""
        response = openai.ChatCompletion.create(
            model="deepseek-v3.2",
            messages=[
                {"role": "system", "content": "你是一个学术论文助手，专门帮助生成论文摘要。"},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content.strip()

    def _create_simple_abstract_prompt(self, content: str, language: str) -> str:
        """创建简单摘要的Prompt"""
        content_preview = content[:2000]  # 简单模式使用较少内容

        if language == "中文":
            return f"""请根据以下论文内容，生成一段简洁的中文摘要：

{content_preview}...

要求：
1. 摘要长度控制在100-150字之间
2. 只包含研究的核心要点：研究主题、主要发现
3. 使用简洁的学术语言
4. 最后提供3-5个关键词

请直接输出摘要内容，不要添加额外解释。"""

        elif language == "英文":
            return f"""Please generate a concise English abstract based on the following paper content:

{content_preview}...

Requirements:
1. Length should be 100-150 words
2. Only include core points: research topic and main findings
3. Use concise academic language
4. Provide 3-5 keywords at the end

Please output the abstract directly, without additional explanations."""

        else:  # 中英双语
            return f"""请根据以下论文内容，生成简洁的中英文双语摘要：

{content_preview}...

要求：
1. 先写中文摘要（100-150字），再写英文摘要（80-120 words）
2. 只包含研究的核心要点
3. 最后提供中英文关键词

请直接输出摘要内容，不要添加额外解释。"""

    def _create_standard_abstract_prompt(self, content: str, language: str) -> str:
        """创建标准摘要的Prompt"""
        content_preview = content[:3000]

        if language == "中文":
            return f"""请根据以下论文内容，生成一段标准的中文摘要：

{content_preview}...

要求：
1. 摘要应完整包含研究目的、方法、结果和结论四个部分
2. 长度控制在200-300字之间
3. 使用规范的学术语言
4. 最后提供3-5个关键词

请直接输出摘要内容，不要添加额外解释。"""

        elif language == "英文":
            return f"""Please generate a standard English abstract based on the following paper content:

{content_preview}...

Requirements:
1. The abstract should include research purpose, methods, results, and conclusions
2. Length should be 200-300 words
3. Use standard academic language
4. Provide 3-5 keywords at the end

Please output the abstract directly, without additional explanations."""

        else:  # 中英双语
            return f"""请根据以下论文内容，生成标准的中英文双语摘要：

{content_preview}...

要求：
1. 先写中文摘要（200-300字），再写英文摘要（150-250 words）
2. 每个摘要应包含研究目的、方法、结果和结论
3. 最后提供中英文关键词

请直接输出摘要内容，不要添加额外解释。"""

    def _create_detailed_abstract_prompt(self, content: str, language: str) -> str:
        """创建详细摘要的Prompt"""
        content_preview = content[:5000]  # 详细模式使用更多内容

        if language == "中文":
            return f"""请根据以下论文内容，生成一段详细的中文摘要：

{content_preview}...

要求：
1. 摘要应详细包含以下内容：
   - 研究背景和目的（详细说明研究意义）
   - 研究方法（详细描述实验设计、数据来源、分析方法等）
   - 研究结果（详细说明主要发现、数据支持）
   - 研究结论（详细阐述贡献、局限性和未来研究方向）
2. 长度控制在400-500字之间
3. 使用规范的学术语言，逻辑清晰
4. 最后提供5-8个关键词

请直接输出摘要内容，不要添加额外解释。"""

        elif language == "英文":
            return f"""Please generate a detailed English abstract based on the following paper content:

{content_preview}...

Requirements:
1. The abstract should include in detail:
   - Research background and purpose (detailed explanation of research significance)
   - Research methods (detailed description of experimental design, data sources, analysis methods, etc.)
   - Research results (detailed explanation of main findings and data support)
   - Research conclusions (detailed elaboration of contributions, limitations, and future research directions)
2. Length should be 400-500 words
3. Use standard academic language with clear logic
4. Provide 5-8 keywords at the end

Please output the abstract directly, without additional explanations."""

        else:  # 中英双语
            return f"""请根据以下论文内容，生成详细的中英文双语摘要：

{content_preview}...

要求：
1. 先写中文摘要（400-500字），再写英文摘要（300-400 words）
2. 每个摘要应详细包含研究背景、目的、方法、结果和结论
3. 使用规范的学术语言，逻辑清晰
4. 最后提供中英文关键词（各5-8个）

请直接输出摘要内容，不要添加额外解释。"""

    def _mock_generate_simple_abstract(self, content: str, language: str) -> str:
        """模拟生成简单摘要"""
        content_length = len(content)

        if language == "中文":
            return f"""本文研究了相关主题，通过分析发现该领域存在重要问题。研究采用实证方法，得出关键结论。研究对后续工作具有参考价值。

关键词：研究主题；实证分析；关键发现"""

        elif language == "英文":
            return f"""This paper studies related topics and finds important issues in this field through analysis. The research adopts empirical methods and draws key conclusions. The research has reference value for subsequent work.

Keywords: research topic; empirical analysis; key findings"""

        else:  # 中英双语
            return f"""中文摘要：
本文研究了相关主题，通过分析发现该领域存在重要问题。研究采用实证方法，得出关键结论。

英文摘要：
This paper studies related topics and finds important issues in this field. The research adopts empirical methods and draws key conclusions.

中文关键词：研究主题；实证分析
英文关键词：research topic; empirical analysis"""

    def _mock_generate_standard_abstract(self, content: str, language: str) -> str:
        """模拟生成标准摘要"""
        content_length = len(content)

        if language == "中文":
            return f"""本文通过分析{content_length}字的论文内容，探讨了相关主题的研究现状和发展趋势。研究目的旨在解决该领域的关键问题，采用文献综述和实证分析相结合的方法。研究发现，该领域存在多个值得深入探究的方向，通过系统的分析提出了创新性的观点。研究结论表明，这些发现对后续研究具有重要参考价值，并为相关实践提供了理论支撑。

关键词：论文分析；学术研究；创新观点；实证分析；理论支撑"""

        elif language == "英文":
            return f"""This paper analyzes the research content of {content_length} words and explores the current status and development trends of related topics. The research purpose is to solve key problems in this field, adopting a combination of literature review and empirical analysis. The study finds that there are several directions worthy of in-depth exploration in this field, and proposes innovative viewpoints through systematic analysis. The research conclusions show that these findings have important reference value for subsequent research and provide theoretical support for related practices.

Keywords: paper analysis; academic research; innovative viewpoints; empirical analysis; theoretical support"""

        else:  # 中英双语
            return f"""中文摘要：
本文通过分析{content_length}字的论文内容，探讨了相关主题的研究现状和发展趋势。研究目的旨在解决该领域的关键问题，采用文献综述和实证分析相结合的方法。研究发现，该领域存在多个值得深入探究的方向，通过系统的分析提出了创新性的观点。研究结论表明，这些发现对后续研究具有重要参考价值。

英文摘要：
This paper analyzes the paper content of {content_length} words and explores the current status and development trends of related topics. The research purpose is to solve key problems in this field, adopting a combination of literature review and empirical analysis. The study finds that there are several directions worthy of in-depth exploration and proposes innovative viewpoints through systematic analysis. The research conclusions show that these findings have important reference value for subsequent research.

中文关键词：论文分析；学术研究；创新观点；实证分析
英文关键词：paper analysis; academic research; innovative viewpoints; empirical analysis"""

    def _mock_generate_detailed_abstract(self, content: str, language: str) -> str:
        """模拟生成详细摘要"""
        content_length = len(content)

        if language == "中文":
            return f"""本文通过深入分析{content_length}字的论文内容，系统探讨了相关主题的研究现状、发展趋势和关键问题。研究背景方面，该领域在理论和实践层面都存在亟待解决的问题，具有重要的研究意义。研究目的旨在通过系统性的文献综述和实证分析，识别该领域的核心问题，并提出创新性的解决方案。

研究方法上，本文采用定性与定量相结合的研究策略。首先，通过系统的文献检索和综述，梳理了该领域的理论基础和研究脉络。其次，采用实证分析方法，收集并分析了相关数据，运用统计分析方法验证了研究假设。数据来源包括公开数据库、实地调研和实验数据等多个渠道，确保了研究的全面性和可靠性。

研究结果方面，通过深入分析发现：第一，该领域存在多个值得深入探究的方向，包括理论创新、方法改进和实践应用等；第二，通过系统的分析提出了创新性的观点和理论框架；第三，实证分析结果支持了研究假设，验证了理论模型的合理性。这些发现为该领域的后续研究提供了重要的理论基础和实证支撑。

研究结论表明，本研究的主要贡献包括：理论层面，丰富了该领域的理论体系，提出了新的研究视角；实践层面，为相关实践提供了可操作的建议和指导。同时，研究也存在一定的局限性，如数据来源的局限性、研究范围的限制等。未来研究可以进一步拓展研究范围，深化理论分析，并开展更多的实证研究以验证和完善理论模型。

关键词：论文分析；学术研究；创新观点；实证分析；理论框架；研究方法；研究贡献；研究局限性"""

        elif language == "英文":
            return f"""This paper systematically explores the current status, development trends, and key issues of related topics through in-depth analysis of the paper content of {content_length} words. In terms of research background, there are urgent problems to be solved in this field at both theoretical and practical levels, which have important research significance. The research purpose is to identify core problems in this field through systematic literature review and empirical analysis, and propose innovative solutions.

In terms of research methods, this paper adopts a research strategy combining qualitative and quantitative approaches. First, through systematic literature search and review, the theoretical foundation and research context of this field are sorted out. Second, empirical analysis methods are used to collect and analyze relevant data, and statistical analysis methods are used to verify research hypotheses. Data sources include public databases, field research, and experimental data, ensuring the comprehensiveness and reliability of the research.

In terms of research results, through in-depth analysis, it is found that: first, there are multiple directions worthy of in-depth exploration in this field, including theoretical innovation, method improvement, and practical application; second, innovative viewpoints and theoretical frameworks are proposed through systematic analysis; third, empirical analysis results support research hypotheses and verify the rationality of theoretical models. These findings provide important theoretical foundation and empirical support for subsequent research in this field.

Research conclusions show that the main contributions of this research include: at the theoretical level, enriching the theoretical system of this field and proposing new research perspectives; at the practical level, providing actionable suggestions and guidance for related practices. At the same time, the research also has certain limitations, such as limitations of data sources and research scope. Future research can further expand the research scope, deepen theoretical analysis, and conduct more empirical research to verify and improve theoretical models.

Keywords: paper analysis; academic research; innovative viewpoints; empirical analysis; theoretical framework; research methods; research contributions; research limitations"""

        else:  # 中英双语
            return f"""中文摘要：
本文通过深入分析{content_length}字的论文内容，系统探讨了相关主题的研究现状、发展趋势和关键问题。研究背景方面，该领域在理论和实践层面都存在亟待解决的问题。研究目的旨在通过系统性的文献综述和实证分析，识别该领域的核心问题，并提出创新性的解决方案。

研究方法上，本文采用定性与定量相结合的研究策略，通过系统的文献检索和综述，梳理了该领域的理论基础和研究脉络，并采用实证分析方法验证了研究假设。数据来源包括公开数据库、实地调研和实验数据等多个渠道。

研究结果方面，通过深入分析发现该领域存在多个值得深入探究的方向，提出了创新性的观点和理论框架，实证分析结果支持了研究假设。研究结论表明，本研究在理论层面丰富了该领域的理论体系，在实践层面为相关实践提供了可操作的建议。同时，研究也存在一定的局限性，未来研究可以进一步拓展研究范围并深化理论分析。

英文摘要：
This paper systematically explores the current status, development trends, and key issues of related topics through in-depth analysis of the paper content of {content_length} words. In terms of research background, there are urgent problems to be solved in this field at both theoretical and practical levels. The research purpose is to identify core problems in this field through systematic literature review and empirical analysis, and propose innovative solutions.

In terms of research methods, this paper adopts a research strategy combining qualitative and quantitative approaches, sorts out the theoretical foundation and research context of this field through systematic literature search and review, and verifies research hypotheses using empirical analysis methods. Data sources include public databases, field research, and experimental data.

In terms of research results, through in-depth analysis, it is found that there are multiple directions worthy of in-depth exploration in this field, innovative viewpoints and theoretical frameworks are proposed, and empirical analysis results support research hypotheses. Research conclusions show that this research enriches the theoretical system of this field at the theoretical level and provides actionable suggestions for related practices at the practical level. At the same time, the research also has certain limitations, and future research can further expand the research scope and deepen theoretical analysis.

中文关键词：论文分析；学术研究；创新观点；实证分析；理论框架；研究方法；研究贡献
英文关键词：paper analysis; academic research; innovative viewpoints; empirical analysis; theoretical framework; research methods; research contributions"""

    def translate_text(
        self,
        text: str,
        target_language: str = "英文",
        mode: Literal["concise", "academic", "general"] = "academic"
    ) -> str:
        """翻译文本
        
        Args:
            text: 要翻译的文本
            target_language: 目标语言（中文/英文）
            mode: 翻译模式（concise-简洁, academic-学术, general-通用）
        """
        if mode == "concise":
            return self.translate_concise(text, target_language)
        elif mode == "general":
            return self.translate_general(text, target_language)
        else:
            return self.translate_academic(text, target_language)

    def translate_concise(self, text: str, target_language: str = "英文") -> str:
        """简洁翻译（简洁模式：简洁明了，去除冗余，保留核心信息）"""
        if not self.use_real_api:
            return self._mock_translate_concise(text, target_language)

        try:
            prompt = self._create_concise_translation_prompt(text, target_language)
            response = self._call_translation_api(prompt, temperature=0.2)
            return response.strip()
        except Exception as e:
            return self._mock_translate_concise(text, target_language)

    def translate_academic(self, text: str, target_language: str = "英文") -> str:
        """学术翻译（学术模式：保持学术风格，使用专业术语，符合学术规范）"""
        if not self.use_real_api:
            return self._mock_translate_academic(text, target_language)

        try:
            prompt = self._create_academic_translation_prompt(text, target_language)
            response = self._call_translation_api(prompt, temperature=0.3)
            return response.strip()
        except Exception as e:
            return self._mock_translate_academic(text, target_language)

    def translate_general(self, text: str, target_language: str = "英文") -> str:
        """通用翻译（通用模式：自然流畅，适合日常交流，保持原意）"""
        if not self.use_real_api:
            return self._mock_translate_general(text, target_language)

        try:
            prompt = self._create_general_translation_prompt(text, target_language)
            response = self._call_translation_api(prompt, temperature=0.4)
            return response.strip()
        except Exception as e:
            return self._mock_translate_general(text, target_language)

    def _call_translation_api(self, prompt: str, temperature: float = 0.3) -> str:
        """调用翻译API的通用方法"""
        response = openai.ChatCompletion.create(
            model="deepseek-v3.2",
            messages=[
                {"role": "system", "content": "你是一个专业的翻译助手。"},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=1000
        )
        return response.choices[0].message.content.strip()

    def _create_concise_translation_prompt(self, text: str, target_language: str) -> str:
        """创建简洁翻译的Prompt"""
        if target_language == "英文":
            return f"""请将以下中文文本翻译成英文，要求简洁明了：

{text}

翻译要求：
1. 去除冗余表达，保留核心信息
2. 使用简洁的词汇和句式
3. 确保意思准确，但表达要精炼
4. 适合快速阅读和理解

请直接输出翻译结果，不要添加任何解释。"""
        else:
            return f"""Please translate the following English text into Chinese, keeping it concise:

{text}

Translation requirements:
1. Remove redundant expressions, keep core information
2. Use concise vocabulary and sentence structures
3. Ensure accurate meaning, but expression should be refined
4. Suitable for quick reading and understanding

Please output the translation directly without any explanation."""

    def _create_academic_translation_prompt(self, text: str, target_language: str) -> str:
        """创建学术翻译的Prompt"""
        if target_language == "英文":
            return f"""请将以下中文学术文本翻译成英文，保持学术风格：

{text}

翻译要求：
1. 使用规范的学术英语表达
2. 保持专业术语的准确性
3. 符合英文学术写作规范
4. 保持原文的逻辑结构和学术严谨性
5. 使用被动语态和正式表达（如适用）

请直接输出翻译结果，不要添加任何解释。"""
        else:
            return f"""Please translate the following English academic text into Chinese, maintaining academic style:

{text}

Translation requirements:
1. Use standard academic Chinese expressions
2. Maintain accuracy of professional terminology
3. Comply with Chinese academic writing standards
4. Preserve the logical structure and academic rigor of the original text
5. Use appropriate formal expressions

Please output the translation directly without any explanation."""

    def _create_general_translation_prompt(self, text: str, target_language: str) -> str:
        """创建通用翻译的Prompt"""
        if target_language == "英文":
            return f"""请将以下中文文本翻译成英文，要求自然流畅：

{text}

翻译要求：
1. 使用自然流畅的英文表达
2. 保持原文的意思和语气
3. 适合日常交流和一般阅读
4. 避免过于正式或过于口语化
5. 确保翻译自然易懂

请直接输出翻译结果，不要添加任何解释。"""
        else:
            return f"""Please translate the following English text into Chinese, keeping it natural and fluent:

{text}

Translation requirements:
1. Use natural and fluent Chinese expressions
2. Maintain the meaning and tone of the original text
3. Suitable for daily communication and general reading
4. Avoid being too formal or too colloquial
5. Ensure the translation is natural and easy to understand

Please output the translation directly without any explanation."""

    def _mock_translate_concise(self, text: str, target_language: str) -> str:
        """模拟简洁翻译"""
        text_length = len(text)
        if target_language == "英文":
            return f"Concise English translation ({text_length} chars): Core content translated clearly and briefly."
        else:
            return f"简洁中文翻译（{text_length}字符）：核心内容清晰简洁地翻译。"

    def _mock_translate_academic(self, text: str, target_language: str) -> str:
        """模拟学术翻译"""
        text_length = len(text)
        if target_language == "英文":
            return f"Academic English translation ({text_length} chars): This text has been translated using formal academic language, maintaining professional terminology and scholarly rigor. The translation adheres to academic writing standards."
        else:
            return f"学术中文翻译（{text_length}字符）：本文已使用规范的学术语言进行翻译，保持专业术语和学术严谨性。翻译符合学术写作规范。"

    def _mock_translate_general(self, text: str, target_language: str) -> str:
        """模拟通用翻译"""
        text_length = len(text)
        if target_language == "英文":
            return f"General English translation ({text_length} chars): This text has been translated naturally and fluently, suitable for everyday communication and general reading."
        else:
            return f"通用中文翻译（{text_length}字符）：本文已自然流畅地翻译，适合日常交流和一般阅读。"