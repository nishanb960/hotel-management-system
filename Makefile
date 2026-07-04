.PHONY: help build up down restart logs shell dbshell migrate makemigrations superuser test backup clean

help:
	@echo "Available commands:"
	@echo "  make build          - Build Docker images"
	@echo "  make up             - Start all containers"
	@echo "  make down           - Stop all containers"
	@echo "  make restart        - Restart all containers"
	@echo "  make logs           - View all logs"
	@echo "  make logs-web       - View web logs"
	@echo "  make logs-celery    - View celery logs"
	@echo "  make shell          - Open Django shell"
	@echo "  make dbshell        - Open MySQL shell"
	@echo "  make migrate        - Run migrations"
	@echo "  make makemigrations - Create new migrations"
	@echo "  make superuser      - Create superuser"
	@echo "  make test           - Run tests"
	@echo "  make backup         - Backup database"
	@echo "  make clean          - Clean everything"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Hotel Management System running at http://localhost:8000"
	@echo "Admin panel: http://localhost:8000/admin"
	@echo "PHPMyAdmin: http://localhost:8080"
	@echo "Redis Commander: http://localhost:8081"

down:
	docker-compose down -v

restart:
	docker-compose restart

logs:
	docker-compose logs -f

logs-web:
	docker-compose logs -f web

logs-celery:
	docker-compose logs -f celery

shell:
	docker-compose exec web python manage.py shell

dbshell:
	docker-compose exec db mysql -u root -p$(DB_ROOT_PASSWORD) hotel_db

migrate:
	docker-compose exec web python manage.py migrate

makemigrations:
	docker-compose exec web python manage.py makemigrations

superuser:
	docker-compose exec web python manage.py createsuperuser

test:
	docker-compose exec web python manage.py test

backup:
	docker-compose exec db mysqldump -u root -p$(DB_ROOT_PASSWORD) --all-databases > backup_$$(date +%Y%m%d_%H%M%S).sql

clean:
	docker-compose down -v
	docker system prune -af