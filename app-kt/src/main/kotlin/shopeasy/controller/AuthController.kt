package shopeasy.controller

import io.micronaut.http.HttpRequest
import io.micronaut.http.HttpResponse
import io.micronaut.http.HttpStatus
import io.micronaut.http.annotation.*
import io.micronaut.security.annotation.Secured
import io.micronaut.security.rules.SecurityRule
import shopeasy.dto.request.LoginRequest
import shopeasy.dto.request.RegisterRequest
import shopeasy.dto.request.RefreshTokenRequest
import shopeasy.dto.response.ApiResponse
import shopeasy.dto.response.AuthMeResponse
import shopeasy.dto.response.TokenResponse
import shopeasy.repository.CustomerRepository
import shopeasy.security.JwtTokenProvider
import shopeasy.service.AuthService

/**
 * Контроллер аутентификации и регистрации
 */
@Controller("/api/v1/auth")
class AuthController(
    private val authService: AuthService,
    private val customerRepository: CustomerRepository,
    private val jwtTokenProvider: JwtTokenProvider
) {

    /**
     * Вход в систему (универсальный для сотрудников и покупателей)
     */
    @Post("/login")
    @Secured(SecurityRule.IS_ANONYMOUS)
    fun login(@Body loginRequest: LoginRequest): HttpResponse<ApiResponse<TokenResponse>> {
        val token = authService.authenticate(loginRequest)

        return if (token != null) {
            HttpResponse.ok(ApiResponse.ok(token))
        } else {
            HttpResponse.status<ApiResponse<TokenResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Неверный email или пароль"))
        }
    }

    /**
     * Регистрация нового покупателя
     */
    @Post("/register")
    @Secured(SecurityRule.IS_ANONYMOUS)
    fun register(@Body registerRequest: RegisterRequest): HttpResponse<ApiResponse<TokenResponse>> {
        // Валидация пароля
        if (registerRequest.password.length < 6) {
            return HttpResponse.badRequest<ApiResponse<TokenResponse>>()
                .body(ApiResponse.error("Пароль должен быть не менее 6 символов"))
        }

        val token = authService.registerCustomer(registerRequest)

        return if (token != null) {
            HttpResponse.status<ApiResponse<TokenResponse>>(HttpStatus.CREATED)
                .body(ApiResponse.ok(token))
        } else {
            HttpResponse.status<ApiResponse<TokenResponse>>(HttpStatus.CONFLICT)
                .body(ApiResponse.error("Пользователь с таким email уже существует"))
        }
    }

    /**
     * Обновление токена
     */
    @Post("/refresh")
    @Secured(SecurityRule.IS_ANONYMOUS)
    fun refresh(@Body refreshRequest: RefreshTokenRequest): HttpResponse<ApiResponse<TokenResponse>> {
        val token = authService.refreshToken(refreshRequest.refreshToken)

        return if (token != null) {
            HttpResponse.ok(ApiResponse.ok(token))
        } else {
            HttpResponse.status<ApiResponse<TokenResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Неверный refresh токен"))
        }
    }

    /**
     * Получение информации о текущем пользователе
     */
    @Get("/me")
    @Secured(SecurityRule.IS_AUTHENTICATED)
    fun me(httpRequest: HttpRequest<*>): HttpResponse<ApiResponse<AuthMeResponse>> {
        val token = httpRequest.headers
            .get("Authorization")
            ?.removePrefix("Bearer ")
            ?: return HttpResponse.status<ApiResponse<AuthMeResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Токен не предоставлен"))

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
