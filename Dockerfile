FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /workspace
COPY pom.xml ./
RUN mvn -B -ntp dependency:go-offline
COPY src ./src
COPY nx ./nx
RUN mvn -B -ntp verify

FROM eclipse-temurin:21-jre-jammy
WORKDIR /app
RUN groupadd --system airframe && useradd --system --gid airframe --home-dir /app airframe
COPY --from=build --chown=airframe:airframe /workspace/target/airframe-structural-designer-0.2.0-SNAPSHOT.jar /app/airframe.jar
ENV SERVER_ADDRESS=0.0.0.0 PORT=8080
USER airframe
EXPOSE 8080
ENTRYPOINT ["java","-XX:MaxRAMPercentage=70","-jar","/app/airframe.jar"]
