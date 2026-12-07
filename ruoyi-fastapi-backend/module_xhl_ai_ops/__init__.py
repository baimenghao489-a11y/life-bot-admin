"""
馨乐惠 AI 运营模块（XHL AI Ops）

独立于 RuoYi 的 system_admin / monitor 模块，专门承载
AI 场景特有的运营能力：
- AI 对话日志查询（admin 视角）
- Token 用量统计
- AI 效果分析
- 用户标签
- 商品知识库管理

本模块的 controller 由 RuoYi 的 auto_register_routers 自动注册
（依赖模块目录命名以 `module_` 开头）。
"""
