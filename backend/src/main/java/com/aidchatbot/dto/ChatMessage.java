package com.aidchatbot.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class ChatMessage {
    private String id;
    private String text;
    private String sender; // "user" 또는 "bot"
    private String serviceId; // 서비스 ID (hr, finance, it, general)
    private String timestamp; // ISO 8601 형식 문자열
    private boolean isMCPEnabled; // MCP 사용 여부

    // 생성자 오버로드
    public ChatMessage(String text, String sender, String serviceId) {
        this.id = java.util.UUID.randomUUID().toString();
        this.text = text;
        this.sender = sender;
        this.serviceId = serviceId;
        this.timestamp = java.time.Instant.now().toString();
        this.isMCPEnabled = false;
    }
}
