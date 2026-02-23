import os
import sys


def create_directory_structure(base_path, structure):
    """
    递归创建目录结构和空文件

    Args:
        base_path (str): 基础路径，所有目录/文件都会创建在这个路径下
        structure (dict): 目录结构配置，格式为 {名称: 内容}
                          - 如果值是 dict，代表是文件夹
                          - 如果值是 None，代表是文件
    """
    # 确保基础路径存在
    os.makedirs(base_path, exist_ok=True)

    for name, content in structure.items():
        current_path = os.path.join(base_path, name)

        try:
            if isinstance(content, dict):
                # 如果是字典，创建文件夹并递归处理子内容
                os.makedirs(current_path, exist_ok=True)
                create_directory_structure(current_path, content)
            elif content is None:
                # 如果是 None，创建空文件
                with open(current_path, 'w', encoding='utf-8') as f:
                    # 创建空文件，无需写入内容
                    pass
                print(f"✅ 创建文件: {current_path}")
            else:
                print(f"⚠️  不支持的类型: {current_path} - {type(content)}")
        except Exception as e:
            print(f"❌ 创建失败 {current_path}: {str(e)}")


if __name__ == "__main__":
    # ==================== 配置区 ====================
    # 根目录名称
    ROOT_DIR = "bean_art_converter"
    # 目录结构配置
    DIR_STRUCTURE = {
        "app.py": None,
        "static": {
            "css": {
                "style.css": None
            },
            "js": {
                "script.js": None
            }
        },
        "templates": {
            "index.html": None
        }
    }
    # ================================================

    # 获取脚本运行的当前目录作为基础路径
    base_directory = os.getcwd()
    root_path = os.path.join(base_directory, ROOT_DIR)

    print(f"开始创建目录结构，根路径: {root_path}")
    print("-" * 50)

    # 创建目录结构
    create_directory_structure(root_path, DIR_STRUCTURE)

    print("-" * 50)
    print("🎉 目录结构创建完成！")