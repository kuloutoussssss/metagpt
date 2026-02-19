// Agent 名称映射（英文 -> 中文）
export const AGENT_NAME_MAP = {
  'zhang_ming': '张明',
  'li_hua': '李华',
  'wang_wei': '王伟',
  'liu_fang': '刘芳'
}

// Agent 角色映射（英文 -> 中文）
export const AGENT_ROLE_MAP = {
  'product_manager': '产品经理',
  'architect': '架构师',
  'engineer': '工程师',
  'code_reviewer': '代码审查员',
  'project_manager': '项目经理',
  'qa_engineer': '测试工程师',
  'ui_designer': 'UI设计师'
}

// 对话角色映射（英文 -> 中文）
export const CONVERSATION_ROLE_MAP = {
  'assistant': '助手',
  'user': '用户',
  'system': '系统'
}

// 获取中文名
export const getAgentName = (englishName) => AGENT_NAME_MAP[englishName] || englishName

// 获取中文角色名
export const getAgentRole = (englishRole) => AGENT_ROLE_MAP[englishRole] || englishRole

// 获取对话角色中文名
export const getConversationRole = (englishRole) => CONVERSATION_ROLE_MAP[englishRole] || englishRole
