DOCKER_COMPOSE=docker compose -f docker-compose.local.yml

up:
	${DOCKER_COMPOSE} up -d --remove-orphans

upbuild:
	${DOCKER_COMPOSE} up --build -d --remove-orphans

logsdjango:
	${DOCKER_COMPOSE} logs -f django

stop:
	${DOCKER_COMPOSE} stop
