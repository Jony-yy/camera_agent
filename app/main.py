# pathlib模块提供了面向对象的文件系统路径操作方法，Path类表示文件系统中的路径，可以方便地进行路径拼接、文件读写等操作
# uuid模块提供了生成唯一标识符的功能，uuid4()函数可以生成一个随机的UUID，用于标识摄像头的唯一性
# io模块提供了处理文件和流的功能，可以用于读取和写入文件内容
from app.vision import analyze_image
from pathlib import Path
from uuid import uuid4
import io
from PIL import Image, UnidentifiedImageError
from fastapi import UploadFile, File
from fastapi import FastAPI, HTTPException
# 导入BaseModel和Field类，用于定义请求体的模型，规定输入数据的格式和约束条件
from pydantic import BaseModel, Field
# 导入Literal类型，用于定义status字段的枚举值
from typing import Literal
class CameraCreate(BaseModel):
    # 定义摄像头创建请求体的模型，包含camera_id和status两个字段
    # camera_id字段是字符串类型，最小长度为1，表示摄像头的唯一标识符
    # status字段是枚举类型，只能取"active"或"inactive"两个值，表示摄像头的状态
    # 用类变量的方式定义字段，可以在请求体中传入对应的值，FastAPI会自动进行验证和解析
    camera_id: str = Field(min_length=1)
    status: Literal["active", "inactive"]
app = FastAPI()
# 创建一个名为UPLOAD_DIR的Path对象，表示上传文件的目录路径，若目录不存在则会自动创建
# mkdir()方法用于创建目录，parents=True表示如果父目录不存在则一并创建，exist_ok=True表示如果目录已存在则不报错
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
cameras = [
    {"camera_id": "1", "status": "active"},
    {"camera_id": "2", "status": "inactive"},
    {"camera_id": "3", "status": "active"}
]

# 用户发送get请求，且请求地址为/health时，返回健康状态
@app.get("/health")
def health_check():
    return {"status": "healthy"}
# 用户发送get请求，且请求地址为/api/v1/cameras/{camera_id}/status时，返回摄像头状态
# camera_id是路径参数，表示摄像头的唯一标识符，动态参数
@app.get("/api/v1/cameras/{camera_id}/status")
def get_camera_status(camera_id: str):
    for camera in cameras:
        if  camera["camera_id"] == camera_id:
            return camera
    raise HTTPException(status_code=404, detail="Camera not found")

# str | None 表示status参数可以是字符串类型，也可以是None类型，表示可选参数 ,=None表示默认值为None可以不传
@app.get("/api/v1/cameras")
def get_cameras(status: str | None = None):
    if status is None:
        return cameras
    return [camera for camera in cameras if camera["status"] == status]

@app.post("/api/v1/cameras")
def add_camera(camera: CameraCreate):
    if camera.camera_id in [c["camera_id"] for c in cameras]:
        raise HTTPException(status_code=400, detail="Camera already exists")
    cameras.append(camera.model_dump())
    return {"message": "Camera added successfully"}

@ app.post("/api/v1/images/upload",status_code=201)
async def upload_image(file: UploadFile = File(...)):
    # 检查文件扩展名
    allowed_extensions = [".jpg", ".jpeg", ".png"]
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"仅允许上传以下格式的图片文件: {', '.join(allowed_extensions)}"
        )
    # 读取文件内容
    content = await file.read()
    # 检查文件大小，限制为10MB
    max_size = 10 * 1024 * 1024  # 10MB
    if len(content) > max_size:
        raise HTTPException(
            status_code=400,
            detail="文件大小超过限制，最大允许10MB"
        )
    # 生成唯一的文件名
    filename = f"{uuid4().hex}{suffix}"
    file_path = UPLOAD_DIR / filename
    try:
        with Image.open(io.BytesIO(content)) as image:
            image.verify()  # 验证图片是否有效
            file_path.write_bytes(content)  # 保存文件
    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="上传的文件不是有效的图片"
        )
    finally:
        await file.close()
    return{
        "filename": filename,
        "size": len(content),
        "message": "图片上传成功"
    }

@app.post("/api/v1/images/{filename}/analyze")
def analyze_uploaded_image(filename: str):
    file_path = UPLOAD_DIR / filename
    if not file_path.is_file() or file_path.name != filename:
        raise HTTPException(status_code=404, detail="图片文件不存在")
    try:
        result = analyze_image(str(file_path))
        return {"filename": filename, "analysis_result": result, "message": "图片分析成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"图片分析失败: {str(e)}")