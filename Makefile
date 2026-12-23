DOCKER_COMPOSE=docker compose -f docker-compose.local.yml

up:
	${DOCKER_COMPOSE} up -d

upbuild:
	${DOCKER_COMPOSE} up --build -d

logsdjango:
	${DOCKER_COMPOSE} logs -f django

stop:
	${DOCKER_COMPOSE} stop
