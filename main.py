from fastapi import FastAPI, HTTPException
from typing import Optional
import aiohttp
from aiohttp import ClientError, ClientResponseError
from pydantic import BaseModel

# 1. 初始化FastAPI应用
app = FastAPI(
    title="天气查询API",
    description="基于FastAPI + aiohttp异步调用OpenWeatherMap接口，查询城市天气信息",
    version="1.0.1",
    docs_url="/docs",      # Swagger UI
    redoc_url="/redoc",    # ReDoc 文档
)

# 2. 配置项（生产环境建议使用环境变量管理）
# TODO: 请替换 YOUR_API_KEY_HERE 为你的 OpenWeatherMap API Key（免费注册: https://home.openweathermap.org/api_keys）
API_KEY = "3ea794c227c9d6d9bd5c82ac9f972f60"  # ←←← 必须修改！
# 修复：URL 末尾不能有空格！
WEATHER_API_URL = "https://api.openweathermap.org/data/2.5/weather".strip()  # 安全起见加 .strip()
REQUEST_TIMEOUT = aiohttp.ClientTimeout(total=10)  # 10秒超时

# 3. 响应模型
class WeatherResponse(BaseModel):
    """天气查询响应数据结构"""
    city: str
    temperature: float      # 摄氏度
    feels_like: float       # 体感温度（摄氏度）
    weather: str            # 天气描述（中文）
    humidity: int           # 湿度（%）
    wind_speed: float       # 风速（m/s）

# 4. 天气查询接口
@app.get(
    "/get_weather",
    summary="查询城市天气",
    description="传入城市名称（支持中英文，如：Beijing、上海、guangzhou），返回核心天气信息",
    response_model=WeatherResponse,  # 明确返回非 Optional（成功时必有数据）
    tags=["天气服务"]
)
async def get_weather(city: str):
    """
    异步查询指定城市的实时天气
    :param city: 城市名称（支持中文/英文/拼音，如：上海、Beijing、shanghai）
    :return: 格式化后的天气信息
    """
    # 校验 API Key（避免使用模板占位符）
    if not API_KEY or API_KEY == "YOUR_API_KEY_HERE":
        raise HTTPException(
            status_code=500,
            detail="❌ 未配置 OpenWeatherMap API Key！请修改代码中的 API_KEY 变量，或使用环境变量。"
        )

    # 校验城市名
    city_clean = city.strip()
    if not city_clean:
        raise HTTPException(status_code=400, detail="⚠️ 城市名称不能为空")

    # 构造请求参数（自动处理中文编码）
    params = {
        "q": city_clean,
        "appid": API_KEY,
        "units": "metric",
    }

    try:
        async with aiohttp.ClientSession(timeout=REQUEST_TIMEOUT) as session:
            async with session.get(WEATHER_API_URL, params=params) as resp:
                print(f"🔵 请求 URL: {resp.url}, 状态码: {resp.status}")
                # 检查 HTTP 状态码
                resp.raise_for_status()
                data = await resp.json()

    except ClientResponseError as e:
        print(f"🔴 OpenWeatherMap 返回状态码: {e.status}, 消息: {e.message}, URL: {e.request_info.url}")
        # 处理 OpenWeatherMap 业务错误
        if e.status == 404:
            detail = f"🌍 城市「{city_clean}」未找到，请检查拼写（支持中英文/拼音）"
        elif e.status == 401:
            detail = "🔑 API Key 无效或未激活。请检查是否已注册并邮箱验证：https://home.openweathermap.org/api_keys"
        elif e.status == 429:
            detail = "⏱️ 请求过于频繁，请稍后再试（免费账号限 60 次/分钟）"
        else:
            detail = f"📡 服务端错误：HTTP {e.status} - {e.message}"
        raise HTTPException(status_code=e.status, detail=detail)

    except ClientError as e:
        # 网络层错误
        raise HTTPException(
            status_code=503,
            detail=f"🌐 网络请求失败：{str(e)}。请检查网络或稍后重试。"
        )

    except Exception as e:
        # 兜底异常
        raise HTTPException(
            status_code=500,
            detail=f"💥 服务器内部错误：{type(e).__name__}: {str(e)}"
        )

    # 5. 解析并格式化数据
    try:
        main = data["main"]
        weather_desc = data["weather"][0]["description"]
        wind = data.get("wind", {})

        return WeatherResponse(
            city=data["name"],
            temperature=round(main["temp"], 1),
            feels_like=round(main["feels_like"], 1),
            weather=weather_desc,
            humidity=main["humidity"],
            wind_speed=round(wind.get("speed", 0.0), 1)
        )
    except KeyError as e:
        raise HTTPException(
            status_code=500,
            detail=f"📦 数据解析失败：OpenWeatherMap 返回结构异常，缺少字段 {e}"
        )


# 6. 健康检查接口（推荐添加）
@app.get("/health", summary="健康检查", tags=["系统"])
async def health_check():
    return {"status": "ok", "service": "Weather API", "time": "2026-01-04T10:00:00Z"}