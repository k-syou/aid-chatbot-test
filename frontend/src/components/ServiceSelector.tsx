import React from 'react';
import { useNavigate } from 'react-router-dom';
import './ServiceSelector.css';

interface ServiceInfo {
  id: string;
  name: string;
  description: string;
  icon: string;
  color: string;
}

const ServiceSelector: React.FC = () => {
  const navigate = useNavigate();

  const services: ServiceInfo[] = [
    {
      id: 'hr',
      name: '인사 서비스',
      description: '인사 규정, 연차, 복리후생 문의',
      icon: '👥',
      color: '#667eea'
    },
    {
      id: 'finance',
      name: '재무 서비스',
      description: '예산, 회계, 경비 처리 문의',
      icon: '💰',
      color: '#764ba2'
    },
    {
      id: 'it',
      name: 'IT 서비스',
      description: '시스템, 네트워크, 보안 문의',
      icon: '💻',
      color: '#f093fb'
    },
    {
      id: 'general',
      name: '일반 문의',
      description: '기타 사내 업무 관련 문의',
      icon: '📋',
      color: '#f5576c'
    }
  ];

  const handleServiceSelect = (serviceId: string) => {
    navigate(`/chat/${serviceId}`);
  };

  return (
    <div className="service-selector-container">
      <div className="header-section">
        <h1>AID Chatbot</h1>
        <p>사내 문서 기반 AI 챗봇 서비스</p>
        <div className="subtitle">
          어떤 서비스에 대해 문의하시겠습니까?
        </div>
      </div>

      <div className="services-grid">
        {services.map((service) => (
          <div
            key={service.id}
            className="service-card"
            onClick={() => handleServiceSelect(service.id)}
            style={{ '--service-color': service.color } as React.CSSProperties}
          >
            <div className="service-icon">{service.icon}</div>
            <h3 className="service-name">{service.name}</h3>
            <p className="service-description">{service.description}</p>
            <div className="service-arrow">→</div>
          </div>
        ))}
      </div>

      <div className="footer-info">
        <p>💡 각 서비스별로 특화된 AI 어시스턴트가 도움을 드립니다</p>
        <p>📚 사내 문서와 정책을 기반으로 정확한 답변을 제공합니다</p>
      </div>
    </div>
  );
};

export default ServiceSelector;
