package shopeasy.security

import org.mindrot.jbcrypt.BCrypt
import jakarta.inject.Singleton

/**
 * Сервис для хеширования и проверки паролей с использованием BCrypt
 */
@Singleton
class PasswordEncoder {

    /**
     * Хеширование пароля
     * @param password пароль в открытом виде
     * @return хешированный пароль
     */
    fun hashPassword(password: String): String {
        return BCrypt.hashpw(password, BCrypt.gensalt(12))
    }

    /**
     * Проверка пароля
     * @param plainPassword пароль в открытом виде
     * @param hashedPassword хешированный пароль
     * @return true если пароль совпадает
     */
    fun verifyPassword(plainPassword: String, hashedPassword: String): Boolean {
        return try {
            BCrypt.checkpw(plainPassword, hashedPassword)
        } catch (e: IllegalArgumentException) {
            false
        }
    }
}
