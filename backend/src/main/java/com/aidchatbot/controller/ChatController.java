package com.aidchatbot.controller;

import com.aidchatbot.dto.ChatMessage;
import com.aidchatbot.service.ChatService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/chat")
@CrossOrigin(origins = { "http://localhost:3000", "http://localhost:3001" })
public class ChatController {

    private final ChatService chatService;

    @Autowired
    public ChatController(ChatService chatService) {
        this.chatService = chatService;
    }

    @PostMapping("/send")
    public ResponseEntity<ChatMessage> sendMessage(@RequestBody ChatMessage userMessage) {
        try {
            // 사용자 메시지 처리 및 AI 응답 생성
            ChatMessage botResponse = chatService.processUserMessage(userMessage);
            return ResponseEntity.ok(botResponse);
        } catch (Exception e) {
            // 에러 발생 시 기본 응답
            ChatMessage errorResponse = new ChatMessage(
                    "죄송합니다. 서비스에 일시적인 문제가 발생했습니다.",
                    "bot",
                    userMessage.getServiceId());
            return ResponseEntity.ok(errorResponse);
        }
    }

    @GetMapping("/history/{serviceId}")
    public ResponseEntity<List<ChatMessage>> getChatHistory(@PathVariable String serviceId) {
        try {
            List<ChatMessage> history = chatService.getChatHistory(serviceId);
            return ResponseEntity.ok(history);
        } catch (Exception e) {
            return ResponseEntity.ok(List.of());
        }
    }

    @GetMapping("/history")
    public ResponseEntity<List<ChatMessage>> getAllChatHistory() {
        try {
            List<ChatMessage> history = chatService.getAllChatHistory();
            return ResponseEntity.ok(history);
        } catch (Exception e) {
            return ResponseEntity.ok(List.of());
        }
    }

    @DeleteMapping("/history/{serviceId}")
    public ResponseEntity<String> clearChatHistory(@PathVariable String serviceId) {
        try {
            chatService.clearChatHistory(serviceId);
            return ResponseEntity.ok("채팅 히스토리가 삭제되었습니다.");
        } catch (Exception e) {
            return ResponseEntity.badRequest().body("히스토리 삭제에 실패했습니다.");
        }
    }

    @GetMapping("/health")
    public ResponseEntity<String> healthCheck() {
        return ResponseEntity.ok("Chat Service is running!");
    }
}
