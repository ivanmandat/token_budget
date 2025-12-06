# Настройка Nginx для Token Budget Frontend

## Текущая ситуация

OpenWebUI работает на порту 8085 и проксируется через nginx на HTTPS (443).
Нужно добавить проксирование для Token Budget Frontend (порт 3000).

## Инструкция по настройке

### Шаг 1: Откройте конфигурацию nginx

```bash
sudo nano /etc/nginx/sites-available/default
```

### Шаг 2: Найдите секцию с location /ws

Найдите блок:

```nginx
location /ws {
    proxy_pass http://llm-local/ws;
    ...
}
```

### Шаг 3: ПОСЛЕ location /ws добавьте новые location блоки

Скопируйте содержимое файла `nginx-budget-location.conf` и вставьте:

```nginx


```

**ВАЖНО:** Добавляйте ДО закрывающей скобки `}` блока `server { listen 443 ssl; ... }`

### Шаг 4: Проверьте конфигурацию

```bash
sudo nginx -t
```

Должно быть:
```
nginx: configuration file /etc/nginx/nginx.conf test is successful
```

### Шаг 5: Перезапустите nginx

```bash
sudo systemctl reload nginx
```

### Шаг 6: Проверьте доступность

Откройте в браузере:

```
https://llm.krit.pro/budget/
```

Или по IP:

```
https://<server-ip>/budget/
```

## Альтернатива: Быстрая команда

Если хотите добавить автоматически (ОСТОРОЖНО, проверьте бэкап!):

```bash
# Создайте резервную копию
sudo cp /etc/nginx/sites-available/default /etc/nginx/sites-available/default.backup

# Вставьте конфигурацию перед последней закрывающей скобкой первого server блока
sudo sed -i '/ssl_certificate_key.*nginx.key;/a\
\
        # Token Budget Frontend\
        location /budget/ {\
                proxy_pass http://127.0.0.1:3000/;\
                proxy_http_version 1.1;\
                proxy_set_header Upgrade $http_upgrade;\
                proxy_set_header Connection '"'"'upgrade'"'"';\
                proxy_set_header Host $host;\
                proxy_cache_bypass $http_upgrade;\
                proxy_set_header X-Real-IP $remote_addr;\
                proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\
                proxy_set_header X-Forwarded-Proto $scheme;\
        }' /etc/nginx/sites-available/default

# Проверьте и перезапустите
sudo nginx -t && sudo systemctl reload nginx
```

## Проверка

После настройки проверьте:

```bash
# 1. Frontend работает локально
curl -s http://localhost:3000/ | grep -i title

# 2. Nginx проксирует корректно
curl -k https://localhost/budget/ | grep -i title

# 3. Откройте в браузере
https://llm.krit.pro/budget/
```

## Troubleshooting

### Ошибка "502 Bad Gateway"
Frontend не запущен:
```bash
cd /home/krit/project_workspace/token_budget/frontend
npm run dev -- --host
```

### Ошибка "404 Not Found"
Проверьте что location добавлен правильно:
```bash
sudo nginx -T | grep -A 10 "location /budget"
```

### SSL предупреждения
Используется самоподписанный сертификат. Это нормально для внутренней сети.
Добавьте исключение в браузере.

## Структура после настройки

```
https://llm.krit.pro/          → OpenWebUI (порт 8085)
https://llm.krit.pro/budget/   → Token Budget Frontend (порт 3000)
http://localhost:8000/         → Token Budget Backend API
```

Frontend обращается к Backend API напрямую через порт 8000 (внутри сервера).

