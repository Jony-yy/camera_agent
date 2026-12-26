import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
api_key = os.getenv("DASHSCOPE_API_KEY")
base_url = os.getenv("DASHSCOPE_BASE_URL")
model = os.getenv("DASHSCOPE_MODEL")

client = OpenAI(api_key=api_key, base_url=base_url)

def analyze_image(image_path: str) -> str:
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"图片不存在: {image_path}")
    # 读取图片文件并进行base64编码
    import base64
    sufix = image_path.suffix.lower()
    mime_type = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png"
    }
    mime_type = mime_type.get(sufix)
    if not mime_type:
        raise ValueError(f"不支持的图片格式: {sufix}")
    image_data = base64.b64encode(
        image_path.read_bytes()
    ).decode("utf-8")
    image_url = f"data:{mime_type};base64,{image_data}"
    response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": "请描述图片中的主要物体、人物和场景。"
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": image_url
                    }
                }
            ]
        }
    ]
    )
    return response.choices[0].message.content
