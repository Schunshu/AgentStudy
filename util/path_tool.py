'''
为整个工程提供一个路径工具类，方便后续维护和使用

'''
import os

def get_project_root() -> str:
    '''
    获取项目根目录的绝对路径
    '''
    # 当前文件的绝对路径
    current_file = os.path.abspath(__file__)
    # 当前文件所在文件夹的绝对路径
    current_dir = os.path.dirname(current_file)
    # 项目根目录的绝对路径
    project_root = os.path.dirname(current_dir)
    return project_root


def get_abs_path(relative_path: str) -> str:
    '''
    根据相对路径获取绝对路径
     - relative_path: 相对于项目根目录的路径，例如 'data/input.txt'
    '''
    project_root = get_project_root()
    abs_path = os.path.join(project_root, relative_path)
    return abs_path

if __name__ == "__main__":
    # 测试路径工具类
    print("项目根目录:", get_project_root())
    print("绝对路径:", get_abs_path('data/input.txt'))