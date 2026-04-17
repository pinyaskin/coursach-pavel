package shopeasy.controller

import io.micronaut.http.HttpResponse
import io.micronaut.http.HttpStatus
import io.micronaut.http.annotation.*
import shopeasy.dto.request.LoginRequest
import shopeasy.dto.request.RefreshTokenRequest
import shopeasy.dto.response.ApiResponse
import shopeasy.dto.response.AuthMeResponse
import shopeasy.dto.response.TokenResponse
import shopeasy.repository.CustomerRepository
import shopeasy.security.JwtTokenProvider
import shopeasy.service.AuthService

/**
 * Контроллер аутентификации
 * Только вход и обновление токена (без регистрации)
 */
@Controller("/api/v1/auth")
class AuthController(
    private val authService: AuthService,
    private val customerRepository: CustomerRepository,
    private val jwtTokenProvider: JwtTokenProvider
) {

    /**
     * Вход в систему (универсальный для сотрудников и покупателей)
     * POST /api/v1/auth/login
     */
    @Post("/login")
    fun login(@Body loginRequest: LoginRequest): HttpResponse<ApiResponse<TokenResponse>> {
        val token = authService.authenticate(loginRequest)

        return if (token != null) {
            HttpResponse.ok<ApiResponse<TokenResponse>>(ApiResponse.ok(token))
        } else {
            HttpResponse.status<ApiResponse<TokenResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Неверный email или пароль"))
        }
    }

    /**
     * Обновление токена
     * POST /api/v1/auth/refresh
     */
    @Post("/refresh")
    fun refresh(@Body refreshRequest: RefreshTokenRequest): HttpResponse<ApiResponse<TokenResponse>> {
        val token = authService.refreshToken(refreshRequest.refreshToken)

        return if (token != null) {
            HttpResponse.ok<ApiResponse<TokenResponse>>(ApiResponse.ok(token))
        } else {
            HttpResponse.status<ApiResponse<TokenResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Неверный refresh токен"))
        }
    }

    /**
     * Информация о текущем пользователе
     * GET /api/v1/auth/me
     */
    @Get("/me")
    fun me(
        @Header("Authorization") authorization: String?
    ): HttpResponse<ApiResponse<AuthMeResponse>> {
        val token = authorization?.removePrefix("Bearer ")
        if (token.isNullOrBlank()) {
            return HttpResponse.status<ApiResponse<AuthMeResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Токен не предоставлен"))
        }

        val email = jwtTokenProvider.getEmailFromToken(token)
        val role = jwtTokenProvider.getRoleFromToken(token)
        val userType = jwtTokenProvider.getUserTypeFromToken(token)

        if (email == null || role == null || userType == null) {
            return HttpResponse.status<ApiResponse<AuthMeResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Неверный токен"))
        }

        // Для покупателей получаем дополнительную информацию
        var fullName: String? = null
        var customerId: Int? = null

        if (userType == "customer") {
            val customer = customerRepository.findByEmail(email)
            fullName = customer?.fullName
            customerId = customer?.customerId
        }

        val response = AuthMeResponse(
            email = email,
            role = role,
            userType = userType,
            fullName = fullName,
            customerId = customerId
        )

        return HttpResponse.ok(ApiResponse.ok(response))
    }
}
