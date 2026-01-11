import re
from pathlib import Path
from typing import Union, Optional

MD_FILE = Path("2023年/2023年-动态内容.md")
IMAGES_DIR = Path("images")

IMG_NAME_PATTERN = r"(\d{8}-\d+-\d+\.(?:png|jpg|jpeg|gif|webp))"

# 匹配错误写法
PATTERNS = [
    # [图片：xxx.jpeg]
    re.compile(rf"\[图片：{IMG_NAME_PATTERN}\]"),

    # ![](xxx.jpeg)
    re.compile(rf"!\[\]\({IMG_NAME_PATTERN}\)"),

    # ![](12月/xxx.jpeg)
    re.compile(rf"!\[\]\(\d+月/{IMG_NAME_PATTERN}\)")
]

def guess_month(filename: str) -> Optional[str]:
    """
    从文件名推断月份，如 202312xx -> 12月
    """
    try:
        month = int(filename[4:6])
        if 1 <= month <= 12:
            return f"{month}月"
    except Exception:
        pass
    return None

def image_exists(month_dir: str, filename: str) -> bool:
    return (IMAGES_DIR / month_dir / filename).exists()

def fix_line(line: str) -> str:
    for pattern in PATTERNS:
        def replacer(match):
            filename = match.group(1)
            month_dir = guess_month(filename)
            if not month_dir:
                return match.group(0)

            if image_exists(month_dir, filename):
                return f"![](images/{month_dir}/{filename})"
            else:
                # 找不到图片就不乱改
                return match.group(0)

        line = pattern.sub(replacer, line)

    return line

def main():
    lines = MD_FILE.read_text(encoding="utf-8").splitlines(keepends=True)
    fixed = [fix_line(line) for line in lines]
    MD_FILE.write_text("".join(fixed), encoding="utf-8")
    print("✅ 图片路径自动修正完成")

if __name__ == "__main__":
    main()
