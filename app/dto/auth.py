from pydantic import BaseModel, ConfigDict


class UserDTO(BaseModel):
    user_id: str
    # 필요 시 추가 필드 정의 (e.g. role, username)

    model_config = ConfigDict(from_attributes=True)
