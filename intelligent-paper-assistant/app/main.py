# app/main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import tempfile
from pathlib import Path

# 加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path='.env', override=True)
except ImportError:
    pass

# 导入服务
from app.services.paper_service import PaperService
from app.services.llm_service import LLMService

app = FastAPI(
    title="智能论文助手API",
    description="基于大模型的学术论文辅助系统",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化服务
paper_service = PaperService()

# 检查是否有真实的API密钥
deepseek_key = os.getenv('DEEPSEEK_API_KEY')
openai_key = os.getenv('OPENAI_API_KEY')
use_real_api = (
    (deepseek_key and deepseek_key != 'your_api_key_here' and len(deepseek_key) > 20) or
    (openai_key and openai_key != 'your_api_key_here' and len(openai_key) > 20)
)

llm_service = LLMService(use_real_api=use_real_api)

# 辅助函数：验证文件类型
def validate_file_type(filename: str, allowed_extensions: list = ['.docx', '.pdf', '.txt']) -> str:
    """验证文件类型并返回文件扩展名"""
    if not filename:
        raise HTTPException(status_code=400, detail="文件名不能为空")
    file_ext = os.path.splitext(filename)[1].lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式。支持格式: {', '.join(allowed_extensions)}"
        )
    return file_ext

# 辅助函数：安全获取文件名
def get_filename(upload_file: UploadFile, default: str = "unknown") -> str:
    """安全获取上传文件的文件名"""
    return getattr(upload_file, 'filename', None) or default


@app.get("/")
async def root():
    api_mode = "真实API模式" if use_real_api else "模拟模式"
    return {
        "message": "智能论文助手API服务已启动",
        "version": "1.0.0",
        "status": "running",
        "mode": api_mode,
        "endpoints": {
            "健康检查": "/health",
            "上传论文": "/api/upload (POST)",
            "格式检查": "/api/check-format (POST)",
            "摘要生成": "/api/generate-abstract (POST)",
            "文本翻译": "/api/translate (POST)"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "paper-assistant", "mode": "real" if use_real_api else "simulation"}


@app.post("/api/upload")
async def upload_paper(file: UploadFile = File(...)):
    """上传并解析论文文档"""
    # 验证文件类型
    filename = get_filename(file)
    file_ext = validate_file_type(filename)

    # 保存临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_path = tmp_file.name

    try:
        # 解析文档
        paper_data = paper_service.parse_document(tmp_path)

        # 分析格式
        format_result = paper_service.analyze_format(paper_data)

        return {
            "status": "success",
            "filename": filename,
            "paper_data": {
                "title": paper_data.get("title", ""),
                "abstract": paper_data.get("abstract", ""),
                "keywords": paper_data.get("keywords", []),
                "total_words": paper_data.get("total_words", 0)
            },
            "format_check": format_result,
            "full_text_preview": paper_data.get("full_text", "")[:500] + "..." if len(
                paper_data.get("full_text", "")) > 500 else paper_data.get("full_text", "")
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文档解析失败: {str(e)}")

    finally:
        # 清理临时文件
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


@app.post("/api/generate-abstract")
async def generate_abstract(
        content: str,
        language: str = "中文",
        abstract_mode: str = "standard"
):
    """生成论文摘要
    
    Args:
        content: 论文内容
        language: 生成语言（中文/英文/中英双语）
        abstract_mode: 摘要模式（simple-简单/简洁, standard-标准/适中, detailed-详细）
    """
    # 将前端传入的中文模式转换为英文模式
    mode_mapping = {
        "简洁": "simple",
        "simple": "simple",
        "适中": "standard",
        "standard": "standard",
        "详细": "detailed",
        "detailed": "detailed"
    }
    mode = mode_mapping.get(abstract_mode.lower(), "standard")
    
    abstract = llm_service.generate_abstract(content, language, mode)

    return {
        "status": "success",
        "abstract": abstract,
        "language": language,
        "abstract_mode": mode,
        "api_mode": "real" if use_real_api else "simulation",
        "input_length": len(content)
    }


@app.post("/api/translate")
async def translate_text(
        text: str,
        target_language: str = "英文",
        translate_mode: str = "academic"
):
    """翻译文本
    
    Args:
        text: 要翻译的文本
        target_language: 目标语言（中文/英文）
        translate_mode: 翻译模式（concise-简洁/简洁翻译, academic-学术/学术翻译, general-通用/通用翻译）
    """
    # 将前端传入的中文模式转换为英文模式
    mode_mapping = {
        "简洁": "concise",
        "简洁翻译": "concise",
        "concise": "concise",
        "学术": "academic",
        "学术翻译": "academic",
        "academic": "academic",
        "通用": "general",
        "通用翻译": "general",
        "general": "general"
    }
    mode = mode_mapping.get(translate_mode.lower(), "academic")
    
    translated = llm_service.translate_text(text, target_language, mode)

    return {
        "status": "success",
        "original": text,
        "translated": translated,
        "target_language": target_language,
        "translate_mode": mode,
        "api_mode": "real" if use_real_api else "simulation",
        "input_length": len(text)
    }


@app.post("/api/check-format")
async def check_format(file: UploadFile = File(...), check_mode: str = "standard"):
    """检查论文格式"""
    # 验证文件类型
    filename = get_filename(file)
    file_ext = validate_file_type(filename)

    # 保存临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
        content = await file.read()
        tmp_file.write(content)
        tmp_path = tmp_file.name

    try:
        # 解析文档
        paper_data = paper_service.parse_document(tmp_path)

        # 分析格式
        format_result = paper_service.analyze_format(paper_data, check_mode)

        return {
            "status": "success",
            "check_mode": check_mode,
            "filename": filename,
            "overall_score": format_result["overall_score"],
            "issues": format_result["issues"],
            "suggestions": format_result["suggestions"],
            "section_count": format_result.get("section_count", 0),
            "word_count": format_result.get("word_count", 0)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"格式检查失败: {str(e)}")

    finally:
        # 清理临时文件
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8000)),
        reload=True,
        log_level="info"
    )