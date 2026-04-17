# Используем layers подход от Micronaut
FROM eclipse-temurin:17-jre

WORKDIR /app-kt

# Копируем слои из build
COPY build/docker/main/layers/app/ app/
COPY build/docker/main/layers/libs/ libs/
COPY build/docker/main/layers/project_libs/ project_libs/
COPY build/docker/main/layers/resources/ resources/
COPY build/docker/main/layers/snapshot_libs/ snapshot_libs/

EXPOSE 8001

ENTRYPOINT ["java", "-cp", "app/*:libs/*:project_libs/*:resources/*:snapshot_libs/*", "shopeasy.ApplicationKt"]
