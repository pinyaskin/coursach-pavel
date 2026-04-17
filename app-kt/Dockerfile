FROM gradle:8.10-jdk17 AS builder

WORKDIR /app-kt

# Копируем файлы сборки
COPY build.gradle.kts settings.gradle.kts gradle.properties ./
COPY gradle ./gradle

# Кэшируем загрузку зависимостей
RUN gradle dependencies --no-daemon || true

# Копируем исходный код
COPY src ./src

# Собираем приложение
RUN gradle build --no-daemon -x test

# Runtime image
FROM eclipse-temurin:17-jre-alpine

WORKDIR /app-kt

# Копируем собранное приложение
COPY --from=builder /app-kt/build/libs/*.jar app.jar

EXPOSE 8001

ENTRYPOINT ["java", "-jar", "app.jar"]
