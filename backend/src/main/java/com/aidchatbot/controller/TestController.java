package com.aidchatbot.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/test")
public class TestController {
    
    @GetMapping("/hello")
    public String hello() {
        return "Hello from AID Chatbot Backend!";
    }
    
    @GetMapping("/status")
    public String status() {
        return "Backend service is running successfully!";
    }
}
