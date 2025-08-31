package com.aidchatbot.service;

import com.aidchatbot.dto.ChatMessage;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;

import java.util.List;
import java.util.ArrayList;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.Collectors;

@Service
public class ChatService {

    @Value("${ai.service.url:http://localhost:8000}")
    private String aiServiceUrl;

    private final RestTemplate restTemplate = new RestTemplate();

    // 메모리 기반 채팅 히스토리 저장 (실제 프로덕션에서는 DB 사용)
    private final ConcurrentHashMap<String, List<ChatMessage>> chatHistory = new ConcurrentHashMap<>();

    public ChatMessage processUserMessage(ChatMessage userMessage) {
        // 사용자 메시지를 히스토리에 저장
        saveMessage(userMessage);

        // AI 서비스로 메시지 전달
        ChatMessage botResponse = callAIService(userMessage);

        // 봇 응답을 히스토리에 저장
        saveMessage(botResponse);

        return botResponse;
    }

    private ChatMessage callAIService(ChatMessage userMessage) {
        try {
            // AI 서비스로 전송할 요청 데이터
            ChatMessage aiRequest = new ChatMessage(
                    userMessage.getText(),
                    userMessage.getSender(),
                    userMessage.getServiceId());
            aiRequest.setMCPEnabled(userMessage.isMCPEnabled());

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            HttpEntity<ChatMessage> request = new HttpEntity<>(aiRequest, headers);

            ResponseEntity<ChatMessage> response = restTemplate.postForEntity(
                    aiServiceUrl + "/chat",
                    request,
                    ChatMessage.class);

            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                return response.getBody();
            }

        } catch (Exception e) {
            // AI 서비스 연결 실패 시 기본 응답
            return createDefaultResponse(userMessage);
        }

        return createDefaultResponse(userMessage);
    }

    private ChatMessage createDefaultResponse(ChatMessage userMessage) {
        String defaultResponse = "안녕하세요! 사내 문서 기반 AI 챗봇입니다. 무엇을 도와드릴까요?";
        return new ChatMessage(defaultResponse, "bot", userMessage.getServiceId());
    }

    public void saveMessage(ChatMessage message) {
        String serviceId = message.getServiceId();
        chatHistory.computeIfAbsent(serviceId, k -> new ArrayList<>()).add(message);
    }

    public List<ChatMessage> getChatHistory(String serviceId) {
        return chatHistory.getOrDefault(serviceId, new ArrayList<>());
    }

    public void clearChatHistory(String serviceId) {
        chatHistory.remove(serviceId);
    }

    public List<ChatMessage> getAllChatHistory() {
        return chatHistory.values().stream()
                .flatMap(List::stream)
                .sorted((m1, m2) -> m1.getTimestamp().compareTo(m2.getTimestamp()))
                .collect(Collectors.toList());
    }
}
