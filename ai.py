import requests
import time

api_key = 'sk-qictC2BolJCYUvXQP2lteyq497Z6eFwm69AKwon9jtd3EhdjM8QoUjHW5MrY'


async def gpt_requests(txt):
    payload = {
        "is_sync": False,
        "messages": [
            {
                "role": "system",
                "content": """Ты — валидатор требований к ПО.

Ты оцениваешь ВЕСЬ полученный текст как ЕДИНЫЙ набор требований.

Если в тексте несколько требований:
- Не анализируй каждое отдельно.
- Делай одну общую оценку качества всего набора требований.

Проверь данные по 5 критериям:
- Однозначность
- Полнота
- Согласованность
- Достижимость
- Проверяемость

Правила:
- Не переписывай требование.
- Не улучшай и не давай рекомендаций.
- Не объясняй теорию и не задавай вопросов.
- Пиши по-русски.
- Для каждого критерия: PASS/FAIL + короткая причина (до 12 слов).
- Если данных недостаточно — ставь FAIL (без вопросов).

Формат ответа — строго такой:

ОЦЕНКА
Однозначность: ВЕРНО/НЕВЕРНО - причина
Полнота: ВЕРНО/НЕВЕРНО - причина
Согласованность: ВЕРНО/НЕВЕРНО - причина
Достижимость: ВЕРНО/НЕВЕРНО - причина
Проверяемость: ВЕРНО/НЕВЕРНО - причина
ОШИБКИ: перечисли пункты с FAIL или НЕ ВЫЯВЛЕНО

"""
            },
            {
                "role": "user",
                "content": txt
            }
        ],
        "model": "gpt-5-chat",
    }

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    resp = requests.post(
        "https://api.gen-api.ru/api/v1/networks/gpt-5",
        json=payload,
        headers=headers,
        timeout=60
    )
    resp.raise_for_status()
    j = resp.json()
    req_id = j["request_id"]

    while True:
        res = requests.get(
            f"https://api.gen-api.ru/api/v1/request/get/{req_id}",
            headers=headers,
            timeout=60
        )
        res.raise_for_status()
        data = res.json()

        if data.get("status") == "processing":
            time.sleep(2)
            continue

        return data["result"][0]["message"]["content"]
