"""
数据库仓库单元测试
"""
import pytest
import tempfile
import os
from pathlib import Path

from database.database import Database


@pytest.fixture
def temp_db():
    """创建临时数据库用于测试"""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    
    # 使用临时路径创建数据库
    db = Database(db_path=path)
    
    yield db
    
    # 清理
    if os.path.exists(path):
        os.remove(path)


class TestProjectRepository:
    """测试项目仓库"""
    
    def test_create_project(self, temp_db):
        """测试创建项目"""
        temp_db.create_project(
            project_id="test_project",
            requirement="测试需求",
            language="Python",
            tech_stack=["FastAPI"]
        )
        
        project = temp_db.get_project("test_project")
        assert project is not None
        assert project["id"] == "test_project"
        assert project["requirement"] == "测试需求"
        assert project["language"] == "Python"
    
    def test_get_all_projects(self, temp_db):
        """测试获取所有项目"""
        temp_db.create_project("proj1", "需求1", "Python", [])
        temp_db.create_project("proj2", "需求2", "JavaScript", [])
        
        projects = temp_db.get_all_projects()
        assert len(projects) >= 2
    
    def test_update_project_status(self, temp_db):
        """测试更新项目状态"""
        temp_db.create_project("proj1", "需求", "Python", [])
        
        temp_db.update_project_status("proj1", "completed", "项目完成")
        
        project = temp_db.get_project("proj1")
        assert project["status"] == "completed"
        assert project["last_error"] == "项目完成"


class TestTaskRepository:
    """测试任务仓库"""
    
    def test_create_task(self, temp_db):
        """测试创建任务"""
        temp_db.create_project("proj1", "需求", "Python", [])
        temp_db.create_task(
            project_id="proj1",
            description="测试任务",
            agent_type="Engineer",
            agent_name="工程师"
        )
        
        tasks = temp_db.get_tasks("proj1")
        assert len(tasks) == 1
        assert tasks[0]["description"] == "测试任务"
    
    def test_update_task_status(self, temp_db):
        """测试更新任务状态"""
        temp_db.create_project("proj1", "需求", "Python", [])
        temp_db.create_task("proj1", "任务", "Engineer", "工程师")
        
        tasks = temp_db.get_tasks("proj1")
        task_id = tasks[0]["id"]
        
        temp_db.update_task_status(task_id, "completed", "任务完成")
        
        updated_tasks = temp_db.get_tasks("proj1")
        assert updated_tasks[0]["status"] == "completed"
        assert updated_tasks[0]["result"] == "任务完成"


class TestMemoryRepository:
    """测试记忆仓库"""
    
    def test_create_memory(self, temp_db):
        """测试创建记忆"""
        temp_db.create_project("proj1", "需求", "Python", [])
        temp_db.create_memory(
            project_id="proj1",
            agent_type="TestAgent",
            agent_name="测试Agent",
            memory_type="context",
            key="test_key",
            value="test_value",
            importance=8
        )
        
        memories = temp_db.get_memories("proj1", "TestAgent")
        assert len(memories) == 1
        assert memories[0]["key"] == "test_key"
    
    def test_get_memories_by_importance(self, temp_db):
        """测试按重要性获取记忆"""
        temp_db.create_project("proj1", "需求", "Python", [])
        temp_db.create_memory("proj1", "TestAgent", "测试", "context", "key1", "value1", 9)
        temp_db.create_memory("proj1", "TestAgent", "测试", "context", "key2", "value2", 5)
        
        important_memories = temp_db.get_memories("proj1", "TestAgent", min_importance=8)
        assert len(important_memories) == 1
        assert important_memories[0]["importance"] == 9


class TestLogRepository:
    """测试日志仓库"""
    
    def test_create_log(self, temp_db):
        """测试创建日志"""
        temp_db.create_project("proj1", "需求", "Python", [])
        temp_db.create_log(
            project_id="proj1",
            level="info",
            message="测试日志"
        )
        
        logs = temp_db.get_logs("proj1")
        assert len(logs) == 1
        assert logs[0]["level"] == "info"
    
    def test_get_logs_by_level(self, temp_db):
        """测试按级别获取日志"""
        temp_db.create_project("proj1", "需求", "Python", [])
        temp_db.create_log("proj1", "info", "信息1")
        temp_db.create_log("proj1", "error", "错误信息")
        temp_db.create_log("proj1", "info", "信息2")
        
        info_logs = temp_db.get_logs("proj1", level="info")
        assert len(info_logs) == 2
        
        error_logs = temp_db.get_logs("proj1", level="error")
        assert len(error_logs) == 1


class TestArtifactRepository:
    """测试工件仓库"""
    
    def test_create_artifact(self, temp_db):
        """测试创建工件"""
        temp_db.create_project("proj1", "需求", "Python", [])
        temp_db.create_artifact(
            project_id="proj1",
            filename="test.py",
            file_type="code",
            content="print('hello')"
        )
        
        artifacts = temp_db.get_artifacts("proj1")
        assert len(artifacts) == 1
        assert artifacts[0]["filename"] == "test.py"
    
    def test_get_artifact_by_filename(self, temp_db):
        """测试按文件名获取工件"""
        temp_db.create_project("proj1", "需求", "Python", [])
        temp_db.create_artifact("proj1", "test.py", "code", "content")
        
        artifact = temp_db.get_artifact_by_filename("proj1", "test.py")
        assert artifact is not None
        assert artifact["content"] == "content"


class TestStatisticsRepository:
    """测试统计仓库"""
    
    def test_get_project_stats(self, temp_db):
        """测试获取项目统计"""
        temp_db.create_project("proj1", "需求", "Python", [])
        temp_db.create_task("proj1", "任务1", "Engineer", "工程师")
        temp_db.create_log("proj1", "info", "日志1")
        temp_db.create_artifact("proj1", "file1.py", "code", "content")
        
        stats = temp_db.get_project_stats("proj1")
        assert stats["total_tasks"] == 1
        assert stats["total_logs"] == 1
        assert stats["total_artifacts"] == 1
    
    def test_get_all_projects_stats(self, temp_db):
        """测试获取所有项目统计"""
        temp_db.create_project("proj1", "需求1", "Python", [])
        temp_db.create_project("proj2", "需求2", "JavaScript", [])
        
        stats = temp_db.get_all_projects_stats()
        assert len(stats) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
