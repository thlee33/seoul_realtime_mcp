"""
서울시 실시간 도시데이터 공간 관제 서버 가동 스크립트
"""

import os
import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    host = os.getenv("HOST", "0.0.0.0")
    print(f"🚀 [Seoul Spatial Monitoring Portal] Starting server on http://localhost:{port}")
    uvicorn.run("app.main:app", host=host, port=port, reload=True)
