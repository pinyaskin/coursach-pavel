package shopeasy

import io.micronaut.runtime.Micronaut

/**
 * Точка входа приложения ShopEasy на Kotlin/Micronaut
 */
fun main(args: Array<String>) {
    Micronaut.build(*args)
        .packages("shopeasy")
        .start()
}
