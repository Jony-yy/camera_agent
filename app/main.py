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
    cameras.append(camera)
    return {"message": "Camera added successfully"}