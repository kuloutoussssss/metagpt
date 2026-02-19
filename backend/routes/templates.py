"""模板管理路由"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict
from auth import require_admin
from templates import get_template_library, list_templates, search_templates, ProjectTemplate
from logger_config import logger

router = APIRouter()


class TemplateCreate(BaseModel):
    id: str
    name: str
    description: str
    tech_stack: str
    category: str
    features: List[str]
    requirement_template: str
    structure: Dict[str, List[str]]


@router.get("/")
async def get_templates_api():
    """获取所有项目模板"""
    try:
        templates = list_templates()
        template_library = get_template_library()
        return {
            "templates": templates,
            "categories": template_library.list_categories(),
            "tech_stacks": template_library.list_tech_stacks(),
            "total": len(templates)
        }
    except Exception as e:
        logger.error(f"获取模板失败: {e}")
        raise HTTPException(status_code=500, detail="获取模板失败")


@router.get("/{template_id}")
async def get_template_api(template_id: str):
    """获取指定模板详情"""
    try:
        template_library = get_template_library()
        template = template_library.get_template(template_id)
        if not template:
            raise HTTPException(status_code=404, detail="模板不存在")
        return template.to_dict()
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取模板详情失败: {e}")
        raise HTTPException(status_code=500, detail="获取模板详情失败")


@router.get("/search")
async def search_templates_api(keyword: str = ""):
    """搜索模板"""
    try:
        templates = search_templates(keyword)
        return {
            "templates": templates,
            "keyword": keyword,
            "total": len(templates)
        }
    except Exception as e:
        logger.error(f"搜索模板失败: {e}")
        raise HTTPException(status_code=500, detail="搜索模板失败")


@router.post("/", dependencies=[Depends(require_admin)])
async def create_template_api(template: TemplateCreate):
    """创建新模板"""
    try:
        template_library = get_template_library()

        if template_library.get_template(template.id):
            raise HTTPException(status_code=400, detail="模板ID已存在")

        new_template = ProjectTemplate(
            id=template.id,
            name=template.name,
            description=template.description,
            tech_stack=template.tech_stack,
            category=template.category,
            features=template.features,
            requirement_template=template.requirement_template,
            structure=template.structure
        )

        template_library.templates[template.id] = new_template

        logger.info(f"创建新模板: {template.id} - {template.name}")
        return {
            "message": "模板创建成功",
            "template": new_template.to_dict()
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建模板失败: {e}")
        raise HTTPException(status_code=500, detail="创建模板失败")
