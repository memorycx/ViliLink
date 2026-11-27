"""维修通知的 HTTP 发送。"""

from __future__ import annotations

import re

import requests

from common.config import Settings


def parse_qq_list(raw: str) -> list[str]:
    """解析逗号/分号/空白分隔的 QQ 号列表，保持顺序并去重。"""
    result: list[str] = []
    seen: set[str] = set()
    for part in re.split(r"[,，;；\s]+", raw or ""):
        qq = part.strip().strip('"').strip("'").strip()
        if not qq or qq in seen:
            continue
        seen.add(qq)
        result.append(qq)
    return result


class QQNotifier:
    def __init__(self, settings: Settings):
        self._settings = settings

    def send_private(self, text: str) -> bool:
        """向配置中的每个维修人员发送私聊消息，全部成功才返回 True。"""
        targets = parse_qq_list(self._settings.report_people_qq)
        if not targets:
            return False
        results = [self._send_one(user_id, text) for user_id in targets]
        return all(results)

    def _send_one(self, user_id: str, text: str) -> bool:
        payload = {
            "user_id": user_id,
            "message": text,
        }
        try:
            response = requests.post(
                self._settings.url_send,
                headers=self._settings.headers_send,
                json=payload,
                timeout=self._settings.request_timeout,
            )
        except requests.RequestException:
            return False
        return response.status_code == 200
