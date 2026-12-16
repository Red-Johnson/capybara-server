# FastAPI는 파이썬에서 API 서버를 빠르게 만들어 주는 프레임워크이다.
import csv
import os.path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel


# ---------------------------------------------------------------------------
# 상수
# ---------------------------------------------------------------------------

IMAGE_DIR = "images"
ATTENDANCE_REWARD_PATH = "tables/AttendanceRewardTable.csv"


# ---------------------------------------------------------------------------
# 앱
# ---------------------------------------------------------------------------

# 서버 하나를 대표하는 앱 객체
app = FastAPI()


# ---------------------------------------------------------------------------
# 요청 본문 모델
# ---------------------------------------------------------------------------

# 가입과 로그인 요청이 같이 쓰는 본문의 모양
class AccountRequest(BaseModel):
    email: str
    password: str


# ---------------------------------------------------------------------------
# 메모리 저장소 (서버를 끄면 사라진다)
# ---------------------------------------------------------------------------

# 가입한 계정을 담는 곳. 이메일이 키이고 비밀번호가 값이다.
accounts = {}

# 저장한 플레이어 데이터를 담는 곳
player = {}


# ---------------------------------------------------------------------------
# 기본
# ---------------------------------------------------------------------------

# GET / 요청에 서버 이름을 돌려준다.
@app.get("/")
def root():
    return "카피바라 서버"


# GET /hello 요청에 인사를 JSON으로 돌려준다.
@app.get("/hello")
def hello(name: str = "카피바라"):
    return {"message": f"안녕하세요, {name}님"}


# ---------------------------------------------------------------------------
# 이미지
# ---------------------------------------------------------------------------

# GET /image/capybara 요청에 카피바라 그림 파일을 돌려준다.
# (아래 /image/{name}보다 먼저 선언해야 이 경로가 먼저 걸린다.)
@app.get("/image/capybara")
def capybara():
    return FileResponse(f"{IMAGE_DIR}/capybara.png")


# 경로 매개변수: 경로를 변수로 받는다.
# GET /image/{name} 요청에 name과 같은 이름의 그림을 돌려준다.
@app.get("/image/{name}")
def image(name: str):
    """name에 따라 이미지를 제공합니다."""
    if os.path.exists(f"{IMAGE_DIR}/{name}.png"):
        return FileResponse(f"{IMAGE_DIR}/{name}.png")
    else:
        raise HTTPException(status_code=404, detail="그런 이미지는 없습니다.")


# ---------------------------------------------------------------------------
# 표
# ---------------------------------------------------------------------------

# GET /tables/attendance_reward 요청에 출석 보상표를 JSON으로 돌려준다.
@app.get("/tables/attendance_reward")
def attendance_reward():
    rewards = []
    with open(ATTENDANCE_REWARD_PATH, encoding="utf-8-sig") as file:
        # 파일의 각 줄이 통째로 따옴표에 싸여 있어, 한 겹 벗긴 뒤 칸으로 나눈다
        lines = [row[0] for row in csv.reader(file) if row]
        for row in csv.DictReader(lines, skipinitialspace=True):
            rewards.append({
                "day": int(row["day"]),
                "type": row["type"],
                "amount": int(row["amount"]),
            })
    return {"rewards": rewards}


# ---------------------------------------------------------------------------
# 계산기
# ---------------------------------------------------------------------------

# GET /add?number1=1&number2=2 요청에 두 수를 더해 돌려준다.
@app.get("/add")
def add(number1: int, number2: int):
    return {"result": number1 + number2}


# GET /sub?number1=5&number2=2 요청에 앞의 수에서 뒤의 수를 빼 돌려준다.
@app.get("/sub")
def sub(number1: int, number2: int):
    return {"result": number1 - number2}


# GET /mul?number1=3&number2=4 요청에 두 수를 곱해 돌려준다.
@app.get("/mul")
def mul(number1: int, number2: int):
    return {"result": number1 * number2}


# GET /div?number1=7&number2=2 요청에 앞의 수를 뒤의 수로 나눠 돌려준다.
@app.get("/div")
def div(number1: int, number2: int):
    # 0으로는 나눌 수 없으므로 400으로 답한다
    if number2 == 0:
        raise HTTPException(status_code=400, detail="0으로 나눌 수 없습니다.")
    return {"result": number1 / number2}


# ---------------------------------------------------------------------------
# 계정
# ---------------------------------------------------------------------------

# POST /auth/register 요청이 오면 본문의 계정을 저장한다.
@app.post("/auth/register")
def register(body: AccountRequest):
    # 이미 있는 이메일이면 400과 이유를 돌려준다.
    if body.email in accounts:
        raise HTTPException(status_code=400, detail="이미 가입한 이메일입니다.")

    accounts[body.email] = body.password
    return {"result": True}


# POST /auth/login 요청에 본문의 계정이 맞으면 이메일을 돌려준다.
@app.post("/auth/login")
def login(body: AccountRequest):
    # 없는 이메일이든 틀린 비밀번호든 같은 401로 돌려준다.
    if accounts.get(body.email) != body.password:
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

    return {"email": body.email}


# ---------------------------------------------------------------------------
# 플레이어
# ---------------------------------------------------------------------------

# GET /player 요청에 저장해 둔 플레이어 데이터를 돌려준다.
@app.get("/player")
def get_player():
    return player


# POST /player 요청이 오면 기존 데이터를 지우고 본문의 데이터로 바꿔 저장한다.
@app.post("/player")
def save_player(player_data: dict):
    player.clear()
    player.update(player_data)
    return player
