import re
from pathlib import Path

MD_FILE = Path("2023年/2023年-动态内容.md")
MONTH_DIR = "12月"
IMAGE_BASE = f"图片&视频/{MONTH_DIR}/"

# 匹配图片文件名
IMG_NAME_PATTERN = r"[\w\-]+?\.(?:png|jpg|jpeg|gif|webp)"

# 匹配三种错误情况
patterns = [
    # [图片：xxx.jpeg]
    re.compile(rf"\[图片：({IMG_NAME_PATTERN})\]"),

    # ![](xxx.jpeg)
    re.compile(rf"!\[\]\(({IMG_NAME_PATTERN})\)"),

    # ![](12月/xxx.jpeg)
    re.compile(rf"!\[\]\({MONTH_DIR}/({IMG_NAME_PATTERN})\)")
]

def fix_line(line: str) -> str:
    for p in patterns:
        line = p.sub(rf"![]({IMAGE_BASE}\1)", line)
    return line

def main():
    lines = MD_FILE.read_text(encoding="utf-8").splitlines(keepends=True)
    fixed_lines = [fix_line(line) for line in lines]
    MD_FILE.write_text("".join(fixed_lines), encoding="utf-8")
    print("✅ 图片路径修正完成")

if __name__ == "__main__":
    main()
