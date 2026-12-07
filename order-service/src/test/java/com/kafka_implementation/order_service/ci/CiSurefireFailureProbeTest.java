package com.kafka_implementation.order_service.ci;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.fail;

class CiSurefireFailureProbeTest {

    @Test
    void shouldDeliberatelyFailForCiVerification() {
        fail("AI-012-A: Intentional Surefire failure probe");
    }
}
