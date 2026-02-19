"""
数据库表结构定义
定义所有数据表的结构
"""
import sqlite3
import logging

logger = logging.getLogger(__name__)


def get_create_table_sql(table_name: str) -> str:
    """
    获取创建表的SQL语句

    Args:
        table_name: 表名

    Returns:
        SQL语句
    """
    table_schemas = {
        'projects': """
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                requirement TEXT NOT NULL,
                tech_stack TEXT NOT NULL,
                project_type TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                output_path TEXT,
                created_at TEXT NOT NULL,
                completed_at TEXT,
                progress REAL DEFAULT 0.0
            )
        """,
        'tasks': """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                name TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                agent_role TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                current_task TEXT,
                progress REAL DEFAULT 0.0,
                created_at TEXT NOT NULL,
                started_at TEXT,
                completed_at TEXT,
                error_message TEXT,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'logs': """
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'artifacts': """
            CREATE TABLE IF NOT EXISTS artifacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                content TEXT,
                file_path TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'audit_logs': """
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                action TEXT NOT NULL,
                resource_type TEXT,
                resource_id TEXT,
                details TEXT,
                ip_address TEXT,
                user_agent TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """,
        'agent_memories': """
            CREATE TABLE IF NOT EXISTS agent_memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                agent_role TEXT NOT NULL,
                memory_type TEXT NOT NULL,
                memory_key TEXT,
                memory_value TEXT,
                importance INTEGER DEFAULT 5,
                access_count INTEGER DEFAULT 0,
                last_accessed TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'agent_conversations': """
            CREATE TABLE IF NOT EXISTS agent_conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                agent_role TEXT NOT NULL,
                turn_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT,
                tokens INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'agent_learnings': """
            CREATE TABLE IF NOT EXISTS agent_learnings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name TEXT NOT NULL,
                agent_role TEXT NOT NULL,
                learning_type TEXT NOT NULL,
                context_pattern TEXT,
                lesson TEXT,
                effectiveness_score REAL DEFAULT 0.0,
                usage_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """,
        'shared_contexts': """
            CREATE TABLE IF NOT EXISTS shared_contexts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                context_key TEXT NOT NULL,
                context_value TEXT NOT NULL,
                updated_by TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'project_checkpoints': """
            CREATE TABLE IF NOT EXISTS project_checkpoints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                checkpoint_name TEXT NOT NULL,
                completed_agents TEXT,
                current_agent_index INTEGER DEFAULT 0,
                project_status TEXT,
                snapshot_data TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'search_history': """
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                keyword TEXT NOT NULL,
                search_type TEXT NOT NULL,
                result_count INTEGER NOT NULL,
                searched_at TEXT NOT NULL
            )
        """,
        'knowledge_items': """
            CREATE TABLE IF NOT EXISTS knowledge_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category TEXT NOT NULL,
                tags TEXT,
                created_by TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'knowledge_history': """
            CREATE TABLE IF NOT EXISTS knowledge_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id INTEGER NOT NULL,
                version INTEGER NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category TEXT NOT NULL,
                tags TEXT,
                updated_by TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (item_id) REFERENCES knowledge_items (id) ON DELETE CASCADE
            )
        """,
        'agent_meetings': """
            CREATE TABLE IF NOT EXISTS agent_meetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                meeting_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                status TEXT NOT NULL,
                participants TEXT,
                decisions TEXT,
                summary TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'collaborators': """
            CREATE TABLE IF NOT EXISTS collaborators (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                permissions TEXT NOT NULL,
                added_by TEXT NOT NULL,
                added_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """,
        'shared_resources': """
            CREATE TABLE IF NOT EXISTS shared_resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_project_id TEXT NOT NULL,
                target_project_id TEXT NOT NULL,
                resource_type TEXT NOT NULL,
                resource_id INTEGER NOT NULL,
                shared_by TEXT NOT NULL,
                shared_at TEXT NOT NULL,
                FOREIGN KEY (source_project_id) REFERENCES projects (id) ON DELETE CASCADE,
                FOREIGN KEY (target_project_id) REFERENCES projects (id) ON DELETE CASCADE
            )
        """
    }

    return table_schemas.get(table_name, "")


def get_create_index_sql(index_name: str) -> str:
    """
    获取创建索引的SQL语句

    Args:
        index_name: 索引标识（table_name_column_name）

    Returns:
        SQL语句
    """
    index_schemas = {
        'idx_projects_status': "CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status)",
        'idx_projects_created_at': "CREATE INDEX IF NOT EXISTS idx_projects_created_at ON projects(created_at)",
        'idx_tasks_project_id': "CREATE INDEX IF NOT EXISTS idx_tasks_project_id ON tasks(project_id)",
        'idx_tasks_status': "CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)",
        'idx_tasks_agent_name': "CREATE INDEX IF NOT EXISTS idx_tasks_agent_name ON tasks(agent_name)",
        'idx_logs_project_id': "CREATE INDEX IF NOT EXISTS idx_logs_project_id ON logs(project_id)",
        'idx_logs_created_at': "CREATE INDEX IF NOT EXISTS idx_logs_created_at ON logs(created_at)",
        'idx_artifacts_project_id': "CREATE INDEX IF NOT EXISTS idx_artifacts_project_id ON artifacts(project_id)",
        'idx_artifacts_type': "CREATE INDEX IF NOT EXISTS idx_artifacts_type ON artifacts(type)",
        'idx_audit_logs_user_id': "CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id)",
        'idx_audit_logs_action': "CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action)",
        'idx_audit_logs_resource_type': "CREATE INDEX IF NOT EXISTS idx_audit_logs_resource_type ON audit_logs(resource_type)",
        'idx_audit_logs_created_at': "CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at)",
        'idx_agent_memories_project_id': "CREATE INDEX IF NOT EXISTS idx_agent_memories_project_id ON agent_memories(project_id)",
        'idx_agent_memories_agent_name': "CREATE INDEX IF NOT EXISTS idx_agent_memories_agent_name ON agent_memories(agent_name)",
        'idx_agent_memories_memory_type': "CREATE INDEX IF NOT EXISTS idx_agent_memories_memory_type ON agent_memories(memory_type)",
        'idx_agent_memories_importance': "CREATE INDEX IF NOT EXISTS idx_agent_memories_importance ON agent_memories(importance)",
        'idx_agent_conversations_project_id': "CREATE INDEX IF NOT EXISTS idx_agent_conversations_project_id ON agent_conversations(project_id)",
        'idx_agent_conversations_agent_name': "CREATE INDEX IF NOT EXISTS idx_agent_conversations_agent_name ON agent_conversations(agent_name)",
        'idx_agent_conversations_turn_id': "CREATE INDEX IF NOT EXISTS idx_agent_conversations_turn_id ON agent_conversations(turn_id)",
        'idx_agent_learnings_agent_name': "CREATE INDEX IF NOT EXISTS idx_agent_learnings_agent_name ON agent_learnings(agent_name)",
        'idx_agent_learnings_learning_type': "CREATE INDEX IF NOT EXISTS idx_agent_learnings_learning_type ON agent_learnings(learning_type)",
        'idx_agent_learnings_effectiveness_score': "CREATE INDEX IF NOT EXISTS idx_agent_learnings_effectiveness_score ON agent_learnings(effectiveness_score DESC)",
        'idx_agent_learnings_created_at': "CREATE INDEX IF NOT EXISTS idx_agent_learnings_created_at ON agent_learnings(created_at DESC)",
        'idx_agent_learnings_usage_count': "CREATE INDEX IF NOT EXISTS idx_agent_learnings_usage_count ON agent_learnings(usage_count DESC)",
        'idx_shared_contexts_project_id': "CREATE INDEX IF NOT EXISTS idx_shared_contexts_project_id ON shared_contexts(project_id)",
        'idx_shared_contexts_context_key': "CREATE INDEX IF NOT EXISTS idx_shared_contexts_context_key ON shared_contexts(context_key)",
        'idx_project_checkpoints_project_id': "CREATE INDEX IF NOT EXISTS idx_project_checkpoints_project_id ON project_checkpoints(project_id)",
        'idx_project_checkpoints_created_at': "CREATE INDEX IF NOT EXISTS idx_project_checkpoints_created_at ON project_checkpoints(created_at)",
        'idx_search_history_user_id': "CREATE INDEX IF NOT EXISTS idx_search_history_user_id ON search_history(user_id)",
        'idx_search_history_searched_at': "CREATE INDEX IF NOT EXISTS idx_search_history_searched_at ON search_history(searched_at)",
        'idx_knowledge_items_project_id': "CREATE INDEX IF NOT EXISTS idx_knowledge_items_project_id ON knowledge_items(project_id)",
        'idx_knowledge_items_category': "CREATE INDEX IF NOT EXISTS idx_knowledge_items_category ON knowledge_items(category)",
        'idx_knowledge_items_tags': "CREATE INDEX IF NOT EXISTS idx_knowledge_items_tags ON knowledge_items(tags)",
        'idx_agent_meetings_project_id': "CREATE INDEX IF NOT EXISTS idx_agent_meetings_project_id ON agent_meetings(project_id)",
        'idx_agent_meetings_meeting_id': "CREATE INDEX IF NOT EXISTS idx_agent_meetings_meeting_id ON agent_meetings(meeting_id)",
        'idx_collaborators_project_id': "CREATE INDEX IF NOT EXISTS idx_collaborators_project_id ON collaborators(project_id)",
        'idx_collaborators_user_id': "CREATE INDEX IF NOT EXISTS idx_collaborators_user_id ON collaborators(user_id)",
        'idx_shared_resources_source_project_id': "CREATE INDEX IF NOT EXISTS idx_shared_resources_source_project_id ON shared_resources(source_project_id)",
        'idx_shared_resources_target_project_id': "CREATE INDEX IF NOT EXISTS idx_shared_resources_target_project_id ON shared_resources(target_project_id)",
        'idx_shared_resources_resource_type': "CREATE INDEX IF NOT EXISTS idx_shared_resources_resource_type ON shared_resources(resource_type)",
        # 复合索引 - 优化常用查询
        'idx_tasks_project_status': "CREATE INDEX IF NOT EXISTS idx_tasks_project_status ON tasks(project_id, status)",
        'idx_tasks_project_agent': "CREATE INDEX IF NOT EXISTS idx_tasks_project_agent ON tasks(project_id, agent_name)",
        'idx_memories_project_agent_type': "CREATE INDEX IF NOT EXISTS idx_memories_project_agent_type ON agent_memories(project_id, agent_name, memory_type)",
        'idx_logs_project_level_created': "CREATE INDEX IF NOT EXISTS idx_logs_project_level_created ON logs(project_id, level, created_at DESC)",
        'idx_conversations_project_agent_turn': "CREATE INDEX IF NOT EXISTS idx_conversations_project_agent_turn ON agent_conversations(project_id, agent_name, turn_id)",
    }

    return index_schemas.get(index_name, "")


async def init_tables(connection) -> None:
    """初始化所有数据表"""
    table_names = [
        'projects', 'tasks', 'logs', 'artifacts', 'audit_logs',
        'agent_memories', 'agent_conversations', 'agent_learnings',
        'shared_contexts', 'project_checkpoints', 'search_history', 'knowledge_items',
        'knowledge_history', 'collaborators', 'shared_resources'
    ]

    for table_name in table_names:
        sql = get_create_table_sql(table_name)
        if sql:
            await connection.execute(sql)

    # 添加会议表
    await connection.execute(get_create_table_sql('agent_meetings'))


async def create_indexes(connection) -> None:
    """创建所有索引"""
    index_names = [
        'idx_projects_status', 'idx_projects_created_at',
        'idx_tasks_project_id', 'idx_tasks_status', 'idx_tasks_agent_name',
        'idx_logs_project_id', 'idx_logs_created_at',
        'idx_artifacts_project_id', 'idx_artifacts_type',
        'idx_audit_logs_user_id', 'idx_audit_logs_action',
        'idx_audit_logs_resource_type', 'idx_audit_logs_created_at',
        'idx_agent_memories_project_id', 'idx_agent_memories_agent_name',
        'idx_agent_memories_memory_type', 'idx_agent_memories_importance',
        'idx_agent_conversations_project_id', 'idx_agent_conversations_agent_name',
        'idx_agent_conversations_turn_id',
        'idx_agent_learnings_agent_name', 'idx_agent_learnings_learning_type',
        'idx_shared_contexts_project_id', 'idx_shared_contexts_context_key',
        'idx_project_checkpoints_project_id', 'idx_project_checkpoints_created_at',
        'idx_search_history_user_id', 'idx_search_history_searched_at',
        'idx_knowledge_items_project_id', 'idx_knowledge_items_category', 'idx_knowledge_items_tags',
        'idx_collaborators_project_id', 'idx_collaborators_user_id',
        'idx_shared_resources_source_project_id', 'idx_shared_resources_target_project_id', 'idx_shared_resources_resource_type',
    ]

    for index_name in index_names:
        sql = get_create_index_sql(index_name)
        if sql:
            await connection.execute(sql)
