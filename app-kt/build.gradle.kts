plugins {
    kotlin("jvm") version "1.9.25"
    kotlin("kapt") version "1.9.25"
    id("io.micronaut.application") version "4.4.2"
    id("io.micronaut.library") version "4.4.2"
}

version = "1.0.0"

group = "shopeasy"

repositories {
    maven {
        url = uri("https://artifactory.tcsbank.ru/artifactory/maven-all")
    }
}

dependencies {
    // Micronaut Core
    implementation("io.micronaut:micronaut-http-server-netty")
    implementation("io.micronaut:micronaut-jackson-databind")
    implementation("io.micronaut:micronaut-runtime")
    implementation("io.micronaut.validation:micronaut-validation")
    
    // Kotlin
    implementation("org.jetbrains.kotlin:kotlin-reflect:1.9.25")
    implementation("io.micronaut.kotlin:micronaut-kotlin-runtime:1.9.25")
    kapt("io.micronaut:micronaut-inject-java")
    kapt("io.micronaut.validation:micronaut-validation-processor")
    
    // Security & JWT
    implementation("io.micronaut.security:micronaut-security-jwt")
    implementation("io.micronaut.security:micronaut-security")
    implementation("io.jsonwebtoken:jjwt-api:0.12.6")
    runtimeOnly("io.jsonwebtoken:jjwt-impl:0.12.6")
    runtimeOnly("io.jsonwebtoken:jjwt-jackson:0.12.6")
    
    // Database
    implementation("io.micronaut.sql:micronaut-jdbc-hikari")
    implementation("org.postgresql:postgresql:42.7.3")
    
    // Logging
    implementation("ch.qos.logback:logback-classic:1.5.6")
    
    // YAML поддержка для application.yml
    runtimeOnly("org.yaml:snakeyaml:2.2")
    
    // BCrypt для хеширования паролей
    implementation("org.mindrot:jbcrypt:0.4")
    
    // Test dependencies
    testImplementation("io.kotest:kotest-runner-junit5:5.8.0")
    testImplementation("io.kotest:kotest-assertions-core:5.8.0")
    testImplementation("io.mockk:mockk:1.13.8")
}

java {
    sourceCompatibility = JavaVersion.toVersion("17")
    targetCompatibility = JavaVersion.toVersion("17")
}

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
        freeCompilerArgs.add("-Xjsr305=strict")
    }
}

application {
    mainClass.set("shopeasy.ApplicationKt")
}

micronaut {
    runtime("netty")
    testRuntime("kotest5")
    processing {
        incremental(true)
        annotations("shopeasy.*")
    }
}

tasks.test {
    useJUnitPlatform()
}
