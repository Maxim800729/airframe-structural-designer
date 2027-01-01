package com.airframe.web;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import tools.jackson.databind.json.JsonMapper;
import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class AnalysisApiTest {
    @LocalServerPort int port;
    private final HttpClient client = HttpClient.newHttpClient();
    private final JsonMapper json = JsonMapper.builder().build();
    private static final String VALID = """
        {"semiSpanM":5,"uniformLoadNPerM":1000,"youngModulusPa":70000000000,
         "secondMomentM4":0.00008,"rootChordM":1.8,"tipChordM":0.9,"intervals":100}
        """;

    private HttpResponse<String> post(String body) throws Exception {
        return client.send(HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/api/analyze"))
                .timeout(Duration.ofSeconds(10)).header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body)).build(), HttpResponse.BodyHandlers.ofString());
    }

    @Test void validRequestReturnsReferenceResponseAndAllStations() throws Exception {
        var response = post(VALID);
        assertEquals(200, response.statusCode());
        var body = json.readTree(response.body());
        assertEquals(5000, body.path("summary").path("rootShearN").asDouble(), 1e-10);
        assertEquals(12500, body.path("summary").path("rootMomentNm").asDouble(), 1e-10);
        assertEquals(0.013950892857142857, body.path("summary").path("tipDeflectionM").asDouble(), 1e-12);
        assertEquals(13.5, body.path("geometry").path("areaM2").asDouble(), 1e-12);
        assertEquals(101, body.path("sections").size());
        assertEquals(.12, body.path("airfoil").path("thicknessRatio").asDouble(), 1e-15);
        assertEquals(161, body.path("airfoil").path("contour").size());
    }

    @Test void geometryDoesNotSilentlyChangeBeamStiffness() throws Exception {
        var response = post(VALID.replace("\"rootChordM\":1.8", "\"rootChordM\":3.6"));
        assertEquals(200, response.statusCode());
        assertEquals(0.013950892857142857,
                json.readTree(response.body()).path("summary").path("tipDeflectionM").asDouble(), 1e-12);
    }

    @Test void invalidMissingAndMalformedInputsReturnBadRequest() throws Exception {
        assertEquals(400, post(VALID.replace("\"semiSpanM\":5", "\"semiSpanM\":-5")).statusCode());
        assertEquals(400, post("{}").statusCode());
        assertEquals(400, post("{broken").statusCode());
        assertEquals(400, post(VALID.replace("\"intervals\":100", "\"intervals\":1001")).statusCode());
        assertEquals(400, post(VALID.replace("\"intervals\":100", "\"thicknessRatio\":0.3")).statusCode());
    }

    @Test void profileThicknessChangesGeometryWithoutChangingBeamResponse() throws Exception {
        var response = post(VALID.replace("\"intervals\":100", "\"thicknessRatio\":0.18"));
        assertEquals(200, response.statusCode());
        var body = json.readTree(response.body());
        assertEquals(.18, body.path("airfoil").path("thicknessRatio").asDouble(), 1e-15);
        assertEquals(.013950892857142857, body.path("summary").path("tipDeflectionM").asDouble(), 1e-12);
    }

    @Test void webPageAndHealthEndpointAreServed() throws Exception {
        var response = client.send(HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/"))
                .GET().build(), HttpResponse.BodyHandlers.ofString());
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("Wing analysis"));
        var health = client.send(HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/api/health"))
                .GET().build(), HttpResponse.BodyHandlers.ofString());
        assertEquals(200, health.statusCode());
        assertEquals("UP", json.readTree(health.body()).path("status").asText());
    }

    @Test void structureLayoutIsReturnedWithoutChangingTheBeam() throws Exception {
        var response = post(VALID.replace("\"semiSpanM\":5", "\"semiSpanM\":6")
                .replace("\"intervals\":100", "\"structureEnabled\":true"));
        assertEquals(200, response.statusCode());
        var body = json.readTree(response.body());
        assertEquals(25, body.path("structure").path("ribStationsM").size());
        assertEquals(.5, body.path("structure").path("actualRibPitchM").asDouble(), 1e-12);
        assertEquals(.2, body.path("structure").path("parameters").path("frontSparRatio").asDouble(), 1e-12);
        assertEquals(.028928571428571428, body.path("summary").path("tipDeflectionM").asDouble(), 1e-12);
        assertEquals(400, post(VALID.replace("\"intervals\":100", "\"frontSparRatio\":0.8,\"rearSparRatio\":0.2")).statusCode());
    }

    @Test void sweptKinkLayoutIsExposedWithIndependentBeamResponse() throws Exception {
        String request = VALID.replace("\"semiSpanM\":5", "\"semiSpanM\":6")
                .replace("\"rootChordM\":1.8", "\"rootChordM\":2.4")
                .replace("\"intervals\":100", "\"structureEnabled\":true,\"quarterChordSweepDeg\":25,\"trailingEdgeKinkSpanM\":1.5");
        var response = post(request);
        assertEquals(200, response.statusCode());
        var body=json.readTree(response.body());
        assertEquals(17.48375176302, body.path("geometry").path("areaM2").asDouble(), 1e-10);
        assertEquals(3, body.path("geometry").path("planformSections").size());
        assertEquals(1.6389586271700018, body.path("geometry").path("planformSections").get(1).path("chordM").asDouble(), 1e-12);
        assertEquals(.028928571428571428, body.path("summary").path("tipDeflectionM").asDouble(), 1e-12);
        assertEquals(25, body.path("structure").path("ribStationsM").size());
        assertEquals(400, post(request.replace("\"trailingEdgeKinkSpanM\":1.5", "\"trailingEdgeKinkSpanM\":6")).statusCode());
        assertEquals(400, post(request.replace("\"quarterChordSweepDeg\":25", "\"quarterChordSweepDeg\":46")).statusCode());
    }
}
