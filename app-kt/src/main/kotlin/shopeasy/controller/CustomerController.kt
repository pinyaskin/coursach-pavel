package shopeasy.controller

import io.micronaut.http.HttpResponse
import io.micronaut.http.HttpStatus
import io.micronaut.http.annotation.*
import io.micronaut.security.annotation.Secured
import io.micronaut.security.rules.SecurityRule
import shopeasy.dto.request.CustomerCreateRequest
import shopeasy.dto.request.CustomerUpdateRequest
import shopeasy.dto.response.ApiResponse
import shopeasy.dto.response.CustomerProfileResponse
import shopeasy.security.JwtTokenProvider
import shopeasy.service.CustomerService

/**
 * Контроллер для управления покупателями
 */
@Controller("/api/v1/customers")
class CustomerController(
    private val customerService: CustomerService,
    private val jwtTokenProvider: JwtTokenProvider
) {

    /**
     * Регистрация нового покупателя
     * POST /api/v1/customers/register
     */
    @Post("/register")
    @Secured(SecurityRule.IS_ANONYMOUS)
    fun register(
        @Body request: CustomerCreateRequest
    ): HttpResponse<ApiResponse<CustomerProfileResponse>> {
        try {
            val customer = customerService.registerCustomer(request)
            return HttpResponse.status<CustomerProfileResponse>(HttpStatus.CREATED)
                .body(ApiResponse.ok(customer, "Покупатель успешно зарегистрирован"))
        } catch (e: IllegalArgumentException) {
            return HttpResponse.badRequest<ApiResponse<CustomerProfileResponse>>()
                .body(ApiResponse.error(e.message ?: "Ошибка регистрации"))
        } catch (e: Exception) {
            return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.CONFLICT)
                .body(ApiResponse.error("Покупатель с таким email уже существует"))
        }
    }

    /**
     * Получение профиля текущего пользователя
     * GET /api/v1/customers/me
     */
    @Get("/me")
    @Secured(SecurityRule.IS_AUTHENTICATED)
    fun me(
        @Header("Authorization") authorization: String?
    ): HttpResponse<ApiResponse<CustomerProfileResponse>> {
        val token = authorization?.removePrefix("Bearer ")
            ?: return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Токен не предоставлен"))

        val email = jwtTokenProvider.getEmailFromToken(token)
            ?: return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Неверный токен"))

        val userType = jwtTokenProvider.getUserTypeFromToken(token)
        if (userType != "customer") {
            return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.FORBIDDEN)
                .body(ApiResponse.error("Доступно только для покупателей"))
        }

        val customer = customerService.getCustomerByEmail(email)
            ?: return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.NOT_FOUND)
                .body(ApiResponse.error("Покупатель не найден"))

        return HttpResponse.ok(ApiResponse.ok(customer))
    }

    /**
     * Обновление профиля текущего пользователя
     * PUT /api/v1/customers/me
     */
    @Put("/me")
    @Secured(SecurityRule.IS_AUTHENTICATED)
    fun updateMe(
        @Body request: CustomerUpdateRequest,
        @Header("Authorization") authorization: String?
    ): HttpResponse<ApiResponse<CustomerProfileResponse>> {
        val token = authorization?.removePrefix("Bearer ")
            ?: return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Токен не предоставлен"))

        val email = jwtTokenProvider.getEmailFromToken(token)
            ?: return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.UNAUTHORIZED)
                .body(ApiResponse.error("Неверный токен"))

        val userType = jwtTokenProvider.getUserTypeFromToken(token)
        if (userType != "customer") {
            return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.FORBIDDEN)
                .body(ApiResponse.error("Доступно только для покупателей"))
        }

        val customer = customerService.getCustomerByEmail(email)
            ?: return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.NOT_FOUND)
                .body(ApiResponse.error("Покупатель не найден"))

        try {
            val updatedCustomer = customerService.updateCustomer(customer.customerId ?: 0, request)
                ?: return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(ApiResponse.error("Ошибка обновления профиля"))

            return HttpResponse.ok(ApiResponse.ok(updatedCustomer, "Профиль успешно обновлён"))
        } catch (e: IllegalArgumentException) {
            return HttpResponse.badRequest<ApiResponse<CustomerProfileResponse>>()
                .body(ApiResponse.error(e.message ?: "Ошибка обновления"))
        }
    }

    /**
     * Получение покупателя по ID
     * GET /api/v1/customers/{id}
     */
    @Get("/{id}")
    @Secured(SecurityRule.IS_AUTHENTICATED)
    fun getById(
        @PathVariable id: Int
    ): HttpResponse<ApiResponse<CustomerProfileResponse>> {
        val customer = customerService.getCustomerById(id)
            ?: return HttpResponse.status<ApiResponse<CustomerProfileResponse>>(HttpStatus.NOT_FOUND)
                .body(ApiResponse.error("Покупатель не найден"))

        return HttpResponse.ok(ApiResponse.ok(customer))
    }
}
