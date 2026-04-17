package shopeasy.unit.security

import io.kotest.core.spec.style.StringSpec
import io.kotest.matchers.shouldBe
import io.kotest.matchers.shouldNotBe
import shopeasy.security.PasswordEncoder

/**
 * Unit тесты для PasswordEncoder
 */
class PasswordEncoderTest : StringSpec({

    val passwordEncoder = PasswordEncoder()

    "Password should be hashed" {
        val password = "testPassword123"
        val hashed = passwordEncoder.hashPassword(password)

        hashed shouldNotBe password
        hashed shouldNotBe null
        (hashed.length > 20) shouldBe true
    }

    "Hashed password should be verified" {
        val password = "testPassword123"
        val hashed = passwordEncoder.hashPassword(password)

        passwordEncoder.verifyPassword(password, hashed) shouldBe true
    }

    "Wrong password should not be verified" {
        val password = "testPassword123"
        val wrongPassword = "wrongPassword"
        val hashed = passwordEncoder.hashPassword(password)

        passwordEncoder.verifyPassword(wrongPassword, hashed) shouldBe false
    }

    "Different hashes for same password" {
        val password = "testPassword123"
        val hash1 = passwordEncoder.hashPassword(password)
        val hash2 = passwordEncoder.hashPassword(password)

        hash1 shouldNotBe hash2
    }

    "Invalid hash should return false" {
        val password = "testPassword123"
        val invalidHash = "invalid_hash_format"

        passwordEncoder.verifyPassword(password, invalidHash) shouldBe false
    }
})
