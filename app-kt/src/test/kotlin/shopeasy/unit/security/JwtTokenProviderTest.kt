package shopeasy.unit.security

import io.kotest.core.spec.style.StringSpec
import io.kotest.matchers.shouldBe
import io.kotest.matchers.shouldNotBe
import shopeasy.security.JwtTokenProvider

/**
 * Unit тесты для JwtTokenProvider
 */
class JwtTokenProviderTest : StringSpec({

    val jwtProvider = JwtTokenProvider()
    val email = "test@example.com"
    val role = "customer"
    val userType = "customer"

    "Access token should be generated" {
        val token = jwtProvider.generateAccessToken(email, role, userType)

        token shouldNotBe null
        token.split(".").size shouldBe 3
    }

    "Refresh token should be generated" {
        val token = jwtProvider.generateRefreshToken(email, role, userType)

        token shouldNotBe null
        token.split(".").size shouldBe 3
    }

    "Access token should be valid" {
        val token = jwtProvider.generateAccessToken(email, role, userType)

        jwtProvider.validateToken(token) shouldBe true
    }

    "Refresh token should be valid" {
        val token = jwtProvider.generateRefreshToken(email, role, userType)

        jwtProvider.validateToken(token) shouldBe true
    }

    "Email should be extracted from token" {
        val token = jwtProvider.generateAccessToken(email, role, userType)

        jwtProvider.getEmailFromToken(token) shouldBe email
    }

    "Role should be extracted from token" {
        val token = jwtProvider.generateAccessToken(email, role, userType)

        jwtProvider.getRoleFromToken(token) shouldBe role
    }

    "User type should be extracted from token" {
        val token = jwtProvider.generateAccessToken(email, role, userType)

        jwtProvider.getUserTypeFromToken(token) shouldBe userType
    }

    "Invalid token should not be validated" {
        val invalidToken = "invalid.token.here"

        jwtProvider.validateToken(invalidToken) shouldBe false
    }

    "Claims should be null for invalid token" {
        val invalidToken = "invalid.token.here"

        jwtProvider.getClaimsFromToken(invalidToken) shouldBe null
    }

    "Email should be null for invalid token" {
        val invalidToken = "invalid.token.here"

        jwtProvider.getEmailFromToken(invalidToken) shouldBe null
    }
})
