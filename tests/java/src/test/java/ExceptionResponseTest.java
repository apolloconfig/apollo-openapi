import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;

import com.ctrip.framework.apollo.openapi.model.ExceptionResponse;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import java.io.IOException;
import java.io.InputStream;
import org.junit.jupiter.api.Test;

class ExceptionResponseTest {
  private final ObjectMapper mapper = new ObjectMapper().registerModule(new JavaTimeModule());

  private ObjectNode forbiddenBody() throws IOException {
    try (InputStream input = getClass().getResourceAsStream("/consumer-read-403.json")) {
      assertNotNull(input, "The captured Portal 403 fixture must be present");
      return (ObjectNode) mapper.readTree(input);
    }
  }

  @Test
  void decodesCapturedPortal403UsingGeneratedModel() throws IOException {
    ObjectNode body = forbiddenBody();
    ExceptionResponse response = mapper.treeToValue(body, ExceptionResponse.class);

    assertEquals(403, response.getStatus());
    assertEquals(body.get("message").asText(), response.getMessage());
    assertEquals(body.get("exception").asText(), response.getException());
    assertEquals(body.get("timestamp").asText(), response.getTimestamp());
    assertEquals(body, mapper.valueToTree(response));
  }

  @Test
  void preservesTimestampPrecisionAndForwardedOffsets() throws IOException {
    ObjectNode body = forbiddenBody();
    for (String timestamp : new String[] {
        "2026-11-23T15:00:00", "2026-11-23T15:00:00.123456789",
        "2026-11-23T15:00:00Z", "2026-11-23T15:00:00+08:00"
    }) {
      body.put("timestamp", timestamp);
      ExceptionResponse response = mapper.treeToValue(body, ExceptionResponse.class);
      assertEquals(timestamp, response.getTimestamp());
      assertEquals(body, mapper.valueToTree(response));
    }
  }

  @Test
  void acceptsErrorBodiesWithoutOptionalTimestamp() throws IOException {
    ObjectNode body = forbiddenBody();
    body.remove("timestamp");
    ExceptionResponse response = mapper.treeToValue(body, ExceptionResponse.class);
    assertEquals(403, response.getStatus());
    assertNull(response.getTimestamp());
  }
}
