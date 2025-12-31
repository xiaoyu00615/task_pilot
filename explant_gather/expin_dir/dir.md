- build -- 打包配置目录
  - pyqt -- PyQt5打包配置(pyinstall.spec)
  - kivy -- kivy打包配置(buildozer.spec)
  
- config -- 全局配置模块
  - __init__.py
  - app_config.py -- 应用配置类
  - pc_config.py  -- PC配置
  
- core -- 核心业务框架(共用，无页面逻辑)
  - __init__.py
  - base_model.py -- 基础数据模型抽象类
  - base_service.py -- 通用模块抽象类

- utils -- 通用工具模块(共用)
  - __init__.py
  - logger.py -- 日志工具类
  - path_helper.py -- 跨平台路径处理模块

- ui_pyqt -- PyQt5 PC端界面模块
  - __init__.py
  - base_window.py -- PyQt基础窗口抽象类(通用行为)
  - main_window.py -- 主窗口类(界面入口)
  - widgets -- 自定义组件目录
    - __init__.py
    - task_lis.py -- 处理列表
    - task_list_mangar.py -- 列表项
  - utils -- 工具
    - task_persistence.py -- 持久化工具

- ui_kivy -- kivy 移动端界面模块
  - __init__.py
  - base_screen.py -- kivy 基础屏幕抽象类
  - main_screen.py -- 主屏幕类(业务界面入口)
  - kv -- kivy kv布局文件
    - base_screen.kv 
    - main_screen.kv
