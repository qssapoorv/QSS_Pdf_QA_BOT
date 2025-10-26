import React from 'react';
import { FaQuestionCircle, FaLightbulb } from 'react-icons/fa';

const SuggestedQuestions = ({ onQuestionClick }) => {
  const suggestedQuestions = [
    "What is QSS Technosoft?",
    "What services does QSS Technosoft provide?",
    "Who are in the Management Team at QSS Technosoft?",
    "Tell me about QSS Technosoft's leave policy.",
    "What is the Maternity Policy at QSS Technosoft?",
    "What is the Policy on Prevention of Sexual Harassment at Work Place at QSS Technosoft?"
  ];

  return (
    <div className="flex flex-col items-center justify-center px-4">
      <div className="mb-6 text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-100 rounded-full mb-4">
          <FaLightbulb className="text-primary-500" size={32} />
        </div>
        <h2 className="text-2xl font-bold text-gray-800 mb-2">
          Welcome to QSSense
        </h2>
        <p className="text-gray-500 max-w-md">
          Your intelligent assistant for QSS Technosoft. Get started by asking a question or try one of these suggestions:
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-3xl w-full">
        {suggestedQuestions.map((question, index) => (
          <button
            key={index}
            onClick={() => onQuestionClick(question)}
            className="group flex items-start gap-3 p-4 bg-white border-2 border-gray-200 hover:border-primary-400 hover:bg-primary-50 rounded-lg transition-all duration-200 text-left shadow-sm hover:shadow-md"
          >
            <div className="flex-shrink-0 mt-1">
              <FaQuestionCircle className="text-gray-400 group-hover:text-primary-500 transition-colors" size={18} />
            </div>
            <span className="text-sm text-gray-700 group-hover:text-primary-700 font-medium">
              {question}
            </span>
          </button>
        ))}
      </div>

      <div className="mt-8 text-center">
        <p className="text-xs text-gray-400">
          Click on any question above or type your own below
        </p>
      </div>
    </div>
  );
};

export default SuggestedQuestions;
