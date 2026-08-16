FROM postgres:15-alpine

COPY schema.sql /docker-entrypoint-initdb.d/
COPY seed-data.sql /docker-entrypoint-initdb.d/

EXPOSE 5432
