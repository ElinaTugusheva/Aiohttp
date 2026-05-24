
import asyncio
import aiohttp
import json

BASE_URL = "http://localhost:8080"


async def test_api():
    async with aiohttp.ClientSession() as session:

        # 1. Health check
        print("1. Health check:")
        async with session.get(f"{BASE_URL}/api/health") as resp:
            result = await resp.json()
            print(f"   Status: {resp.status}, Response: {result}")

        # 2. Регистрация пользователя
        print("\n2. Регистрация:")
        async with session.post(f"{BASE_URL}/api/register",
                                json={"email": "user@example.com", "password": "password123"}) as resp:
            result = await resp.json()
            print(f"   Status: {resp.status}, Response: {result}")

        # 3. Вход в систему
        print("\n3. Вход:")
        async with session.post(f"{BASE_URL}/api/login",
                                json={"email": "user@example.com", "password": "password123"}) as resp:
            result = await resp.json()
            token = result.get('token')
            print(f"   Status: {resp.status}, Token: {token[:50] if token else 'None'}...")

        if token:
            headers = {"Authorization": token}

            # 4. Создание объявления
            print("\n4. Создание объявления:")
            async with session.post(f"{BASE_URL}/api/ad",
                                    json={"title": "Продам кота", "description": "Пушистый кот ищет дом"},
                                    headers=headers) as resp:
                ad = await resp.json()
                ad_id = ad.get('id')
                print(f"   Status: {resp.status}, Ad created: {ad}")

            # 5. Получение всех объявлений
            print("\n5. Получение всех объявлений:")
            async with session.get(f"{BASE_URL}/api/ads") as resp:
                ads_list = await resp.json()
                print(f"   Status: {resp.status}, Total ads: {len(ads_list)}")

            # 6. Получение конкретного объявления
            print("\n6. Получение объявления по ID:")
            async with session.get(f"{BASE_URL}/api/ad/{ad_id}") as resp:
                result = await resp.json()
                print(f"   Status: {resp.status}, Ad: {result}")

            # 7. Редактирование объявления
            print("\n7. Редактирование объявления:")
            async with session.put(f"{BASE_URL}/api/ad/{ad_id}",
                                   json={"title": "Продам пушистого кота", "description": "Очень ласковый кот"},
                                   headers=headers) as resp:
                try:
                    result = await resp.json()
                    print(f"   Status: {resp.status}, Updated: {result}")
                except Exception as e:
                    text = await resp.text()
                    print(f"   Status: {resp.status}, Error: {text}")

            # 8. Регистрация второго пользователя
            print("\n8. Регистрация второго пользователя:")
            async with session.post(f"{BASE_URL}/api/register",
                                    json={"email": "hacker@example.com", "password": "hack123"}) as resp:
                result = await resp.json()
                print(f"   Status: {resp.status}, Response: {result}")

            # 9. Вход второго пользователя
            print("\n9. Вход второго пользователя:")
            async with session.post(f"{BASE_URL}/api/login",
                                    json={"email": "hacker@example.com", "password": "hack123"}) as resp:
                result = await resp.json()
                hacker_token = result.get('token')
                print(f"   Status: {resp.status}, Token obtained: {hacker_token is not None}")

            # 10. Попытка редактирования чужим пользователем
            print("\n10. Попытка редактирования чужим пользователем:")
            async with session.put(f"{BASE_URL}/api/ad/{ad_id}",
                                   json={"title": "Взломано!"},
                                   headers={"Authorization": hacker_token}) as resp:
                try:
                    result = await resp.json()
                    print(f"    Status: {resp.status}, Response: {result}")
                except Exception as e:
                    text = await resp.text()
                    print(f"    Status: {resp.status}, Response: {text}")

            # 11. Удаление объявления (владельцем)
            print("\n11. Удаление объявления:")
            async with session.delete(f"{BASE_URL}/api/ad/{ad_id}", headers=headers) as resp:
                try:
                    result = await resp.json()
                    print(f"    Status: {resp.status}, Response: {result}")
                except Exception as e:
                    text = await resp.text()
                    print(f"    Status: {resp.status}, Response: {text}")

            # 12. Выход из системы
            print("\n12. Выход из системы:")
            async with session.post(f"{BASE_URL}/api/logout", headers=headers) as resp:
                try:
                    result = await resp.json()
                    print(f"    Status: {resp.status}, Response: {result}")
                except Exception as e:
                    text = await resp.text()
                    print(f"    Status: {resp.status}, Response: {text}")

        print("\n✅ Тестирование завершено!")


if __name__ == '__main__':
    asyncio.run(test_api())