package shopeasy.security

import io.jsonwebtoken.*
import io.jsonwebtoken.security.Keys
import jakarta.inject.Singleton
import java.util.*
import javax.crypto.SecretKey

/**
 * Сервис для генерации и валидации JWT токенов
 */
@Singleton
class JwtTokenProvider {

    companion object {
        private const val ACCESS_TOKEN_EXPIRATION = 60 * 60 * 1000L // 1 час
        private const val REFRESH_TOKEN_EXPIRATION = 7 * 24 * 60 * 60 * 1000L // 7 дней
        private const val SECRET_KEY_STRING = "your-super-secret-key-change-in-production-min-32-chars"
    }

    private val secretKey: SecretKey = Keys.hmacShaKeyFor(SECRET_KEY_STRING.toByteArray())

    /**
     * Генерация access токена
     * @param email email пользователя
     * @param role роль пользователя
     * @param userType тип пользователя (customer/employee)
     * @return JWT токен
     */
    fun generateAccessToken(email: String, role: String, userType: String): String {
        return Jwts.builder()
            .subject(email)
            .claim("role", role)
            .claim("userType", userType)
            .issuedAt(Date())
            .expiration(Date(System.currentTimeMillis() + ACCESS_TOKEN_EXPIRATION))
            .signWith(secretKey)
            .compact()
    }

    /**
     * Генерация refresh токена
     * @param email email пользователя
     * @param role роль пользователя
     * @param userType тип пользователя
     * @return JWT токен
     */
    fun generateRefreshToken(email: String, role: String, userType: String): String {
        return Jwts.builder()
            .subject(email)
            .claim("role", role)
            .claim("userType", userType)
            .issuedAt(Date())
            .expiration(Date(System.currentTimeMillis() + REFRESH_TOKEN_EXPIRATION))
            .signWith(secretKey)
            .compact()
    }

    /**
     * Валидация токена
     * @param token JWT токен
     * @return true если токен валиден
     */
    fun validateToken(token: String): Boolean {
        return try {
            Jwts.parser()
                .verifyWith(secretKey)
                .build()
                .parseSignedClaims(token)
            true
        } catch (e: Exception) {
            false
        }
    }

    /**
     * Получение claims из токена
     * @param token JWT токен
     * @return Claims или null если токен невалиден
     */
    fun getClaimsFromToken(token: String): Claims? {
        return try {
            Jwts.parser()
                .verifyWith(secretKey)
                .build()
                .parseSignedClaims(token)
                .payload
        } catch (e: Exception) {
            null
        }
    }

    /**
     * Получение email из токена
     * @param token JWT токен
     * @return email или null
     */
    fun getEmailFromToken(token: String): String? {
        return getClaimsFromToken(token)?.subject
    }

    /**
     * Получение роли из токена
     * @param token JWT токен
     * @return роль или null
     */
    fun getRoleFromToken(token: String): String? {
        return getClaimsFromToken(token)?.get("role", String::class.java)
    }

    /**
     * Получение типа пользователя из токена
     * @param token JWT токен
     * @return тип пользователя или null
     */
    fun getUserTypeFromToken(token: String): String? {
        return getClaimsFromToken(token)?.get("userType", String::class.java)
    }
}
