package shopeasy.exception

import io.micronaut.http.HttpRequest
import io.micronaut.http.HttpResponse
import io.micronaut.http.HttpStatus
import io.micronaut.http.annotation.Produces
import io.micronaut.http.server.exceptions.ExceptionHandler
import jakarta.inject.Singleton
import shopeasy.dto.response.ApiResponse

/**
 * Глобальный обработчик исключений
 */
@Produces
@Singleton
class GlobalExceptionHandler : ExceptionHandler<Exception, HttpResponse<ApiResponse<Unit>>> {

    override fun handle(request: HttpRequest<*>?, exception: Exception): HttpResponse<ApiResponse<Unit>> {
        return when (exception) {
            is IllegalArgumentException -> {
                HttpResponse.badRequest(ApiResponse.error(exception.message ?: "Неверный аргумент"))
            }
            is SecurityException -> {
                HttpResponse.status<ApiResponse<Unit>>(HttpStatus.FORBIDDEN)
                    .body(ApiResponse.error("Доступ запрещён"))
            }
            else -> {
                HttpResponse.status<ApiResponse<Unit>>(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error("Внутренняя ошибка сервера"))
            }
        }
    }
}

/**
 * Исключение для ошибок аутентификации
 */
class AuthenticationException(message: String) : Exception(message)

/**
 * Исключение для ошибок авторизации
 */
class AuthorizationException(message: String) : Exception(message)

/**
 * Исключение для ошибок валидации
 */
class ValidationException(message: String) : Exception(message)

/**
 * Исключение для ошибок не найдено
 */
class NotFoundException(message: String) : Exception(message)
