#!/bin/sh
# 테스트 DB(<DB이름>_test)를 만든다. pytest 가 매번 지우고 새로 채우는 DB 라서 개발 DB 와 나눈다.
# mysql 이미지가 볼륨을 처음 만들 때 한 번만 실행한다 (/docker-entrypoint-initdb.d).
# 이미 있는 볼륨에는 직접 실행한다: docker compose exec mysql sh /docker-entrypoint-initdb.d/01-create-test-db.sh
set -e

mysql -uroot -p"$MYSQL_ROOT_PASSWORD" <<EOSQL
CREATE DATABASE IF NOT EXISTS \`${MYSQL_DATABASE}_test\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
GRANT ALL PRIVILEGES ON \`${MYSQL_DATABASE}_test\`.* TO '${MYSQL_USER}'@'%';
EOSQL
