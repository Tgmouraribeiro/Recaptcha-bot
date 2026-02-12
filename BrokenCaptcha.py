import aiohttp
import asyncio
import requests
import pandas as pd
from lxml import html


class CaptchaRepository:
    def __init__(self):
        self.api_key = "3602178af5e61165cb193bccc012d066"
        self.site_key = "6LeXI2csAAAAAEdvHDyj5EK6Yc5zDY2jksaerQk3"
        self.website_url = "https://frenqulabi.com/login"


    async def create_task(self):

        payload = {
            "clientKey": self.api_key,
            "task": {
                "type": "RecaptchaV2Task",
                "websiteURL": self.website_url,
                "websiteKey": self.site_key
            }
        }

        async with aiohttp.ClientSession() as session:
            try:
                response = await session.post("https://api.capmonster.cloud/createTask", json=payload)
                data = await response.json(content_type=None)
                print(f"Resposta da requisição create_task: {data}")

                if data.get("errorId") == 0:
                    external_id = data.get("taskId")
                    return external_id
                else:
                    return None
            except Exception as e:
                return None



    async def check_is_ready(self, external_id, max_attempts=30, delay_seconds=5):
        payload = {
            "clientKey": self.api_key,
            "taskId": external_id
        }

        async with aiohttp.ClientSession() as session:
            for attempt in range(max_attempts):
                try:
                    response = await session.post("https://api.capmonster.cloud/getTaskResult", json=payload)
                    data = await response.json(content_type=None)
                    print(f"Resposta da requisição check_is_ready: {data}")

                    if data.get("status") == "ready":
                        token = data.get("solution", {}).get("gRecaptchaResponse")
                        return token

                    if data.get("errorId") != 0:
                        return "ERROR"

                    if attempt < max_attempts - 1:
                        await asyncio.sleep(delay_seconds)

                except Exception as e:
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(delay_seconds)
                    else:
                        return None
            return None

async def main():
    captcha = CaptchaRepository()

    captcha.api_key = '3602178af5e61165cb193bccc012d066'
    captcha.site_key = '6LeXI2csAAAAAEdvHDyj5EK6Yc5zDY2jksaerQk3'
    captcha.website_url = 'https://frenqulabi.com/login'

    task_id = await captcha.create_task()
    if not task_id:
        print('Não foi possivel capturar task_id')
        return
    print('task criada ID:', task_id)
    token = await captcha.check_is_ready(task_id)
    if token:
        print("\n=== TOKEN OBTIDO (gRecaptchaResponse) ===\n")
        print(token)

    if token == 'ERROR':
        print('Erro no retorno da API')
    elif token:
        print('token capturado', token)



    headers = {
        'Host': 'frenqulabi.com',
        # 'Content-Length': '2313',
        'Cache-Control': 'max-age=0',
        'Sec-Ch-Ua': '"Not(A:Brand";v="8", "Chromium";v="144"',
        'Sec-Ch-Ua-Mobile': '?0',
        'Sec-Ch-Ua-Platform': '"Windows"',
        'Accept-Language': 'pt-BR,pt;q=0.9',
        'Origin': 'https://frenqulabi.com',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-User': '?1',
        'Sec-Fetch-Dest': 'document',
        'Referer': 'https://frenqulabi.com/login',
        # 'Accept-Encoding': 'gzip, deflate, br',
        'Priority': 'u=0, i',
    }

    data = {
        'email': 'aaaa@gmail.com',
        'password': '12345',
        'g-recaptcha-response': token,
    }

    response = requests.post('https://frenqulabi.com/login', headers=headers, data=data, verify=False)

    mensagem_validacao = []

    tree = html.fromstring(response.text)
    validated_token = tree.xpath('/html/body/main/section[1]/p')[0]
    mensagem_validacao.append(validated_token.text.strip())
    chave = {'Mensagem Login': mensagem_validacao, 'Token': token}
    df = pd.DataFrame(chave)
    df.to_csv('caminho.csv', sep=';', index=False, encoding='utf-8-sig')


if __name__ == "__main__":
    asyncio.run(main())

asyncio.run(main())



