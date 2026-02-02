import { Quiz } from '../types'

export const mockQuizzes: Quiz[] = [
  {
    id: 'quiz-1',
    videoId: 'vid-1',
    questions: [
      {
        id: 'q1-1',
        question: 'What is the primary purpose of the useState hook in React?',
        options: [
          'To fetch data from an API',
          'To manage component state',
          'To handle side effects',
          'To create refs',
        ],
        correctAnswer: 1,
        explanation: 'useState is used to add state to functional components.',
        concept: 'useState hook',
      },
      {
        id: 'q1-2',
        question: 'When does the useEffect hook run by default?',
        options: [
          'Only on component mount',
          'Only on component unmount',
          'After every render',
          'Never automatically',
        ],
        correctAnswer: 2,
        explanation: 'By default, useEffect runs after every render unless dependencies are specified.',
        concept: 'useEffect hook',
      },
      {
        id: 'q1-3',
        question: 'How do you create a custom hook in React?',
        options: [
          'By extending the Hook class',
          'By creating a function that starts with "use"',
          'By using the @hook decorator',
          'Custom hooks are not possible',
        ],
        correctAnswer: 1,
        explanation: 'Custom hooks are JavaScript functions that start with "use" and can call other hooks.',
        concept: 'Custom hooks',
      },
    ],
  },
  {
    id: 'quiz-2',
    videoId: 'vid-2',
    questions: [
      {
        id: 'q2-1',
        question: 'What is the difference between "interface" and "type" in TypeScript?',
        options: [
          'They are exactly the same',
          'Interfaces can be extended, types cannot',
          'Interfaces can be reopened, types cannot',
          'Types are faster at compile time',
        ],
        correctAnswer: 2,
        explanation: 'Interfaces support declaration merging (reopening), while types do not.',
        concept: 'Interfaces vs Types',
      },
      {
        id: 'q2-2',
        question: 'What does the "?" symbol mean in TypeScript properties?',
        options: [
          'The property is required',
          'The property is optional',
          'The property is readonly',
          'The property is private',
        ],
        correctAnswer: 1,
        explanation: 'The ? symbol marks a property as optional.',
        concept: 'Optional properties',
      },
      {
        id: 'q2-3',
        question: 'What is a generic in TypeScript?',
        options: [
          'A way to make code less specific',
          'A way to create reusable components with type safety',
          'A deprecated feature',
          'A runtime type checker',
        ],
        correctAnswer: 1,
        explanation: 'Generics allow you to create reusable components that work with multiple types while maintaining type safety.',
        concept: 'Generics',
      },
    ],
  },
  {
    id: 'quiz-3',
    videoId: 'vid-3',
    questions: [
      {
        id: 'q3-1',
        question: 'What is the compound component pattern?',
        options: [
          'Using multiple components in one file',
          'Components that share implicit state',
          'Components with multiple props',
          'Components that render twice',
        ],
        correctAnswer: 1,
        explanation: 'Compound components share implicit state to create a cohesive API.',
        concept: 'Compound components',
      },
      {
        id: 'q3-2',
        question: 'What problem do render props solve?',
        options: [
          'Slow rendering',
          'Code reuse and logic sharing',
          'Styling issues',
          'Type safety',
        ],
        correctAnswer: 1,
        explanation: 'Render props enable component logic sharing without using HOCs.',
        concept: 'Render props',
      },
    ],
  },
  {
    id: 'quiz-4',
    videoId: 'vid-4',
    questions: [
      {
        id: 'q4-1',
        question: 'What does "utility-first" mean in Tailwind CSS?',
        options: [
          'CSS for utility apps only',
          'Using small, single-purpose classes',
          'Writing utilities in JavaScript',
          'Avoiding CSS altogether',
        ],
        correctAnswer: 1,
        explanation: 'Utility-first means using small, single-purpose classes to build designs.',
        concept: 'Utility-first CSS',
      },
      {
        id: 'q4-2',
        question: 'How do you apply responsive styles in Tailwind?',
        options: [
          'Using @media queries',
          'Using breakpoint prefixes like md: lg:',
          'Writing custom CSS',
          'Responsive is not supported',
        ],
        correctAnswer: 1,
        explanation: 'Tailwind uses breakpoint prefixes (sm:, md:, lg:, xl:) for responsive design.',
        concept: 'Responsive design',
      },
    ],
  },
]
