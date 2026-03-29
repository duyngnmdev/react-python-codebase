#!/usr/bin/env node
/* eslint-disable no-useless-escape */
/* eslint-disable no-undef */

/**
 * I18n Compliance Scanner
 * Scans JSX/TSX files to ensure all user-visible labels use t('key') pattern
 * Prevents running/building if hardcoded strings are found
 */

import { readFileSync, readdirSync, statSync } from 'fs';
import { join, extname } from 'path';
import { fileURLToPath } from 'url';
import { dirname } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const projectRoot = join(__dirname, '..');

// Configuration
const CONFIG = {
  // Only scan JSX/TSX files
  extensions: ['.tsx', '.jsx'],

  // Directories to scan
  scanDirs: ['src/pages', 'src/components'],

  // Directories to ignore
  ignoreDirs: ['node_modules', 'dist', 'build', '.git'],

  // Files to ignore
  ignoreFiles: ['vite-env.d.ts', 'main.tsx', 'App.tsx'],

  // Technical attributes that should be ignored
  technicalAttributes: [
    'className',
    'id',
    'key',
    'type',
    'role',
    'aria-describedby',
    'htmlFor',
    'name',
    'autoComplete',
    'src',
    'href',
    'target',
    'rel',
    'method',
    'action',
    'encType',
    'accept',
    'multiple',
    'disabled',
    'readOnly',
    'required',
    'pattern',
    'min',
    'max',
    'step',
    'rows',
    'cols',
    'wrap',
    'size',
    'maxLength',
    'minLength',
    'tabIndex',
    'data-testid',
    'data-cy',
    'style',
    'width',
    'height',
    'viewBox',
    'xmlns',
    'fill',
    'stroke',
    'strokeWidth',
    'strokeLinecap',
    'strokeLinejoin',
    'd',
    'transform',
    'opacity',
  ],

  // User-facing attributes that should use t() (these will be flagged if hardcoded)
  userFacingAttributes: [
    'placeholder',
    'title',
    'aria-label',
    'alt',
  ],
};

class I18nComplianceScanner {
  constructor() {
    this.violations = [];
    this.scannedFiles = 0;
    this.totalLines = 0;
  }

  /**
   * Main scanning method
   */
  async scan() {
    console.log('🔍 Starting I18n Compliance Scan for JSX/TSX files...\n');

    for (const dir of CONFIG.scanDirs) {
      const fullPath = join(projectRoot, dir);
      if (this.directoryExists(fullPath)) {
        await this.scanDirectory(fullPath);
      }
    }

    return this.generateReport();
  }

  /**
   * Check if directory exists
   */
  directoryExists(path) {
    try {
      return statSync(path).isDirectory();
    } catch {
      return false;
    }
  }

  /**
   * Scan a directory recursively
   */
  async scanDirectory(dirPath) {
    const items = readdirSync(dirPath);

    for (const item of items) {
      const fullPath = join(dirPath, item);
      const stat = statSync(fullPath);

      if (stat.isDirectory()) {
        if (!CONFIG.ignoreDirs.includes(item)) {
          await this.scanDirectory(fullPath);
        }
      } else if (stat.isFile()) {
        const ext = extname(item);
        if (
          CONFIG.extensions.includes(ext) &&
          !CONFIG.ignoreFiles.includes(item)
        ) {
          await this.scanFile(fullPath);
        }
      }
    }
  }

  /**
   * Scan a single file for violations
   */
  async scanFile(filePath) {
    try {
      const content = readFileSync(filePath, 'utf-8');
      const lines = content.split('\n');
      this.scannedFiles++;
      this.totalLines += lines.length;

      const relativePath = filePath.replace(projectRoot + '/', '');

      // Parse the entire file to understand JSX structure
      const violations = this.findHardcodedLabels(content, relativePath);
      this.violations.push(...violations);
    } catch (error) {
      console.warn(`⚠️  Could not scan file: ${filePath} - ${error.message}`);
    }
  }

  /**
   * Find hardcoded labels in JSX content
   */
  findHardcodedLabels(content, filePath) {
    const violations = [];
    const lines = content.split('\n');

    // Skip files that don't contain JSX
    if (!content.includes('<') || !content.includes('>')) {
      return violations;
    }

    lines.forEach((line, index) => {
      const lineNumber = index + 1;
      const trimmedLine = line.trim();

      // Skip empty lines, comments, and imports
      if (
        !trimmedLine ||
        trimmedLine.startsWith('//') ||
        trimmedLine.startsWith('/*') ||
        trimmedLine.startsWith('*') ||
        trimmedLine.startsWith('import ') ||
        trimmedLine.startsWith('export ')
      ) {
        return;
      }

      // Skip lines that already use t() function
      if (this.lineUsesTranslation(line)) {
        return;
      }

      // Find JSX text content (text between tags)
      const jsxTextViolations = this.findJSXTextViolations(
        line,
        lineNumber,
        filePath,
      );
      violations.push(...jsxTextViolations);

      // Find hardcoded strings in JSX attributes (but not technical ones)
      const attributeViolations = this.findJSXAttributeViolations(
        line,
        lineNumber,
        filePath,
      );
      violations.push(...attributeViolations);

      // Find hardcoded strings in JSX expressions
      const expressionViolations = this.findJSXExpressionViolations(
        line,
        lineNumber,
        filePath,
      );
      violations.push(...expressionViolations);
    });

    return violations;
  }

  /**
   * Check if line already uses translation function
   */
  lineUsesTranslation(line) {
    return line.includes(`t('`) || line.includes('t("') || line.includes('t(`');
  }

  /**
   * Check if line is TypeScript/JavaScript code (not JSX content)
   */
  isTypeScriptCode(line) {
    const trimmed = line.trim();

    // Type and interface names (common patterns in UI components)
    if (/^(type|interface)\s+\w+/.test(trimmed) ||
      /\w+(Props|Config|Options|State|Context|Type|Interface)(\s*<.*>)?(\s*=|\s*extends|\s*{)/.test(trimmed) ||
      /^export\s+(type|interface)/.test(trimmed)) {
      return true;
    }

    // Lines that look like TypeScript type definitions
    if (
      // Type intersections and unions
      /^&\s+\w+/.test(trimmed) ||
      /^\|\s+\w+/.test(trimmed) ||
      // Pure type names on their own line (common in component files)
      /^\w+(Props|Type|Interface|Config|Options|State|Context|Handler|Ref|Element|Component|Event|Error|Response|Request|Data|Model|Schema|Enum|Union|Tuple)$/i.test(trimmed) ||
      // React/HTML types
      /^(React\.\w+|HTML\w*Element|\w*Event)$/.test(trimmed) ||
      // Generic types
      /^[A-Z]\w*<.*>$/.test(trimmed)
    ) {
      return true;
    }

    // Interface definitions
    if (
      trimmed.startsWith('interface ') ||
      (trimmed.includes(': ') &&
        (trimmed.includes('=>') ||
          trimmed.includes('Promise') ||
          trimmed.includes('void')))
    ) {
      return true;
    }

    // Type definitions
    if (
      trimmed.startsWith('type ') ||
      trimmed.startsWith('const ') ||
      trimmed.startsWith('let ') ||
      trimmed.startsWith('var ')
    ) {
      return true;
    }

    // Function definitions and calls
    if (
      trimmed.startsWith('function ') ||
      trimmed.includes('= (') ||
      trimmed.includes('=> ') ||
      trimmed.includes('()') ||
      (trimmed.includes('(') && trimmed.includes(')'))
    ) {
      return true;
    }

    // Import/export statements
    if (trimmed.startsWith('import ') || trimmed.startsWith('export ')) {
      return true;
    }

    // Control flow statements
    if (
      trimmed.startsWith('if ') ||
      trimmed.startsWith('else') ||
      trimmed.startsWith('for ') ||
      trimmed.startsWith('while ') ||
      trimmed.startsWith('switch ') ||
      trimmed.startsWith('case ') ||
      trimmed.startsWith('try ') ||
      trimmed.startsWith('catch ') ||
      trimmed.startsWith('finally ')
    ) {
      return true;
    }

    // Return statements
    if (trimmed.startsWith('return ')) {
      return true;
    }

    // Object/array definitions with colons and semicolons
    if (
      trimmed.includes(': ') &&
      (trimmed.endsWith(';') || trimmed.endsWith(',') || trimmed.endsWith('{'))
    ) {
      return true;
    }

    // Lines ending with semicolons (likely JS/TS statements)
    if (trimmed.endsWith(';')) {
      return true;
    }

    // Lines with curly braces (likely JS/TS blocks)
    if (
      trimmed.startsWith('{') ||
      trimmed.endsWith('{') ||
      trimmed.startsWith('}') ||
      trimmed.endsWith('}')
    ) {
      return true;
    }

    // Destructuring patterns - variables ending with comma (common in destructuring)
    if (
      trimmed.endsWith(',') &&
      !trimmed.includes('<') &&
      !trimmed.includes('>')
    ) {
      return true;
    }

    // Variable names that look like camelCase identifiers (common in destructuring)
    if (/^[a-z][a-zA-Z0-9]*,?$/.test(trimmed)) {
      return true;
    }

    // Generic type parameters
    if (
      trimmed.includes('<') &&
      trimmed.includes('>') &&
      !trimmed.includes('</') &&
      (trimmed.includes('[]') ||
        trimmed.includes('Promise') ||
        trimmed.includes('void'))
    ) {
      return true;
    }

    // Method calls with dots
    if (
      trimmed.includes('.') &&
      (trimmed.includes('(') || trimmed.includes('='))
    ) {
      return true;
    }

    // Variable assignments
    if (
      trimmed.includes('=') &&
      !trimmed.includes('==') &&
      !trimmed.includes('===')
    ) {
      return true;
    }

    // Spread operator
    if (trimmed.startsWith('...')) {
      return true;
    }

    return false;
  }

  /**
   * Find hardcoded text between JSX tags
   */
  findJSXTextViolations(line, lineNumber, filePath) {
    const violations = [];

    // Skip lines that are clearly TypeScript/JavaScript code
    if (this.isTypeScriptCode(line)) {
      return violations;
    }

    // Pattern 1: Text between JSX tags on the same line: >text<
    const jsxTextPattern = />([^<>{}]+)</g;
    let match;

    while ((match = jsxTextPattern.exec(line)) !== null) {
      const text = match[1].trim();

      if (this.isHardcodedLabel(text)) {
        violations.push({
          file: filePath,
          line: lineNumber,
          text: text,
          fullLine: line.trim(),
          type: 'JSX_TEXT',
          suggestion: this.getSuggestion(text),
        });
      }
    }

    // Pattern 2: Text that appears to be JSX content on its own line
    // This catches text that's indented and appears to be inside JSX tags
    const trimmedLine = line.trim();

    // Check if this line contains text that looks like JSX content
    // (not a tag, not a comment, not an expression, just plain text)
    if (
      trimmedLine &&
      !trimmedLine.startsWith('<') &&
      !trimmedLine.endsWith('>') &&
      !trimmedLine.startsWith('{') &&
      !trimmedLine.endsWith('}') &&
      !trimmedLine.startsWith('//') &&
      !trimmedLine.startsWith('/*') &&
      !trimmedLine.includes('=') && // Not an attribute
      !trimmedLine.includes(':') && // Not an object property
      !trimmedLine.includes('=>') && // Not an arrow function
      !trimmedLine.includes('(') && // Not a function call
      !trimmedLine.includes(')') && // Not a function call
      !trimmedLine.includes(';') && // Not a JS statement
      !trimmedLine.includes('.') && // Not a method call
      line.match(/^\s+/) && // Line is indented (suggesting it's inside JSX)
      this.isHardcodedLabel(trimmedLine)
    ) {
      violations.push({
        file: filePath,
        line: lineNumber,
        text: trimmedLine,
        fullLine: line.trim(),
        type: 'JSX_TEXT',
        suggestion: this.getSuggestion(trimmedLine),
      });
    }

    return violations;
  }

  /**
   * Find hardcoded strings in JSX attributes (excluding technical ones)
   */
  findJSXAttributeViolations(line, lineNumber, filePath) {
    const violations = [];

    // Pattern to match attribute="value" or attribute='value'
    const attributePattern = /(\w+)=["']([^"']+)["']/g;
    let match;

    while ((match = attributePattern.exec(line)) !== null) {
      const attributeName = match[1];
      const attributeValue = match[2];

      // Skip technical attributes
      if (CONFIG.technicalAttributes.includes(attributeName)) {
        continue;
      }

      // Skip if it's a URL, path, or technical value (unless it's a user-facing attribute)
      if (
        !CONFIG.userFacingAttributes.includes(attributeName) &&
        this.isTechnicalValue(attributeValue)
      ) {
        continue;
      }

      if (this.isHardcodedLabel(attributeValue)) {
        violations.push({
          file: filePath,
          line: lineNumber,
          text: attributeValue,
          fullLine: line.trim(),
          type: 'JSX_ATTRIBUTE',
          attribute: attributeName,
          suggestion: this.getSuggestion(attributeValue),
        });
      }
    }

    return violations;
  }

  /**
   * Find hardcoded strings in JSX expressions {string}
   */
  findJSXExpressionViolations(line, lineNumber, filePath) {
    const violations = [];

    // Pattern to match {"string"} or {'string'} expressions
    const expressionPattern = /\{["']([^"']+)["']\}/g;
    let match;

    while ((match = expressionPattern.exec(line)) !== null) {
      const text = match[1];

      if (this.isHardcodedLabel(text)) {
        violations.push({
          file: filePath,
          line: lineNumber,
          text: text,
          fullLine: line.trim(),
          type: 'JSX_EXPRESSION',
          suggestion: this.getSuggestion(text),
        });
      }
    }

    return violations;
  }

  /**
   * Check if text is a hardcoded label that should use t()
   */
  isHardcodedLabel(text) {
    // Skip empty or very short text
    if (!text || text.length < 1) {
      return false;
    }

    // Skip if it doesn't contain any letters
    if (!/[a-zA-Z]/.test(text)) {
      return false;
    }

    // Skip technical values
    if (this.isTechnicalValue(text)) {
      return false;
    }

    // Any text with letters that's not technical is likely a user-facing label
    return true;
  }

  /**
   * Check if value is technical (not user-facing)
   */
  isTechnicalValue(text) {
    const trimmed = text.trim();

    // Empty or very short
    if (trimmed.length === 0) {
      return true;
    }

    // Boolean operators and logical expressions
    if (/^[!&|]/.test(trimmed) || /^(true|false)$/.test(trimmed)) {
      return true;
    }

    // Ternary operators and conditional expressions
    if (trimmed.includes('?') || trimmed.includes(':')) {
      return true;
    }

    // Mathematical operations (with numbers or variables)
    if (/[\+\-\*\/\%]/.test(trimmed)) {
      return true;
    }

    // Template literals with variables
    if (/^\`.*\$\{.*\}\`$/.test(trimmed)) {
      return true;
    }

    // Variable references and function calls
    if (/^[\w$]+[\[\(\.]/.test(trimmed) || /[\)\]]\w*$/.test(trimmed)) {
      return true;
    }

    // TypeScript type patterns
    if (
      // Common TypeScript type suffixes
      /\w+(Props|Type|Interface|Config|Options|State|Context|Handler|Ref|Element|Component|Event|Error|Response|Request|Data|Model|Schema|Enum|Union|Tuple)$/i.test(trimmed) ||
      // TypeScript intersection types (& VariantProps)
      /^&\s*\w+/.test(trimmed) ||
      // TypeScript union types (| string)
      /^\|\s*\w+/.test(trimmed) ||
      // Generic type parameters
      /^[A-Z]\w*<.*>$/.test(trimmed) ||
      // React component type patterns
      /^React\.\w+/.test(trimmed) ||
      // HTML element type patterns
      /^HTML\w*Element$/.test(trimmed) ||
      // Event type patterns
      /\w*Event$/.test(trimmed)
    ) {
      return true;
    }

    // Numbers only
    if (/^\d+(\.\d+)?$/.test(trimmed)) {
      return true;
    }

    // CSS classes (contains dashes, colons, or common CSS patterns)
    if (
      /^[\w\-\s:]+$/.test(trimmed) &&
      (trimmed.includes('-') ||
        trimmed.includes(':') ||
        /^(bg|text|border|rounded|shadow|flex|grid|w|h|max|min|p|m|space|gap|justify|items|self|order|col|row|inset|top|right|bottom|left|z|opacity|scale|rotate|translate|skew|origin|cursor|pointer|select|resize|outline|ring|divide|sr|not|sr|focus|hover|active|disabled|group|peer|first|last|odd|even|visited|target|default|checked|indeterminate|placeholder|autofill|invalid|valid|required|optional|read|motion|print|dark|sm|md|lg|xl|2xl)-/.test(
          trimmed,
        ))
    ) {
      return true;
    }

    // URLs and paths
    if (
      /^(https?:\/\/|\/|\.\/|\.\.\/)/.test(trimmed) ||
      trimmed.includes('.com') ||
      trimmed.includes('.org')
    ) {
      return true;
    }

    // File extensions
    if (
      /\.(js|ts|jsx|tsx|css|scss|json|png|jpg|jpeg|gif|svg|ico|pdf|doc|docx|xls|xlsx|zip|tar|gz)$/i.test(
        trimmed,
      )
    ) {
      return true;
    }

    // SVG path data
    if (
      /^[MLCZHVSQTAmlczhvsqta0-9\s\.\-,]+$/.test(trimmed) &&
      trimmed.length > 10
    ) {
      return true;
    }

    // Color codes
    if (
      /^#[0-9a-fA-F]{3,8}$/.test(trimmed) ||
      /^rgb\(|rgba\(|hsl\(|hsla\(/.test(trimmed)
    ) {
      return true;
    }

    // Common technical identifiers (camelCase, snake_case, kebab-case without spaces)
    if (
      /^[a-z][a-zA-Z0-9_-]*$/.test(trimmed) &&
      !trimmed.includes(' ') &&
      trimmed.length < 20
    ) {
      return true;
    }

    // Email addresses
    if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmed)) {
      return true;
    }

    // UUIDs
    if (
      /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(
        trimmed,
      )
    ) {
      return true;
    }

    return false;
  }

  /**
   * Get suggestion for fixing the violation
   */
  getSuggestion(text) {
    const normalized = text
      .toLowerCase()
      .replace(/[^a-z0-9\s]/g, '')
      .replace(/\s+/g, ' ')
      .trim();

    // Common patterns
    const commonWords = {
      login: 'auth.login',
      logout: 'auth.logout',
      'sign in': 'auth.login',
      'sign out': 'auth.logout',
      'sign up': 'auth.signup',
      register: 'auth.register',
      email: 'auth.email',
      password: 'auth.password',
      welcome: 'auth.welcome',
      'welcome back': 'auth.welcomeBack',
      home: 'navigation.home',
      dashboard: 'navigation.dashboard',
      profile: 'navigation.profile',
      settings: 'navigation.settings',
      about: 'navigation.about',
      help: 'navigation.help',
      save: 'common.save',
      cancel: 'common.cancel',
      delete: 'common.delete',
      edit: 'common.edit',
      create: 'common.create',
      update: 'common.update',
      submit: 'common.submit',
      search: 'common.search',
      loading: 'common.loading',
      error: 'common.error',
      success: 'common.success',
      'click me': 'common.clickMe',
      'click here': 'common.clickHere',
      'learn more': 'common.learnMore',
      'read more': 'common.readMore',
      'get started': 'common.getStarted',
      'try again': 'common.tryAgain',
      back: 'common.back',
      next: 'common.next',
      previous: 'common.previous',
      continue: 'common.continue',
      finish: 'common.finish',
      done: 'common.done',
      close: 'common.close',
      open: 'common.open',
      yes: 'common.yes',
      no: 'common.no',
      ok: 'common.ok',
      confirm: 'common.confirm',
    };

    if (commonWords[normalized]) {
      return `t('${commonWords[normalized]}')`;
    }

    // Smart key generation based on text content and context
    const words = normalized.split(' ').filter(word => word.length > 0);

    if (words.length === 0) {
      return `t('common.yourKey')`;
    }

    // Single word suggestions
    if (words.length === 1) {
      const word = words[0];

      // Check if it's likely a page title or heading
      if (text === text.charAt(0).toUpperCase() + text.slice(1)) {
        return `t('pages.yourPage.${word}') or t('common.${word}')`;
      }

      return `t('common.${word}')`;
    }

    // Multi-word suggestions
    if (words.length > 1) {
      const camelCaseKey =
        words[0] +
        words
          .slice(1)
          .map(w => w.charAt(0).toUpperCase() + w.slice(1))
          .join('');

      // Check if it looks like a page title or heading
      if (
        text
          .split(' ')
          .every(word => word.charAt(0) === word.charAt(0).toUpperCase())
      ) {
        return `t('pages.yourPage.${camelCaseKey}') or t('common.${camelCaseKey}')`;
      }

      // Check if it looks like a sentence
      if (
        text.charAt(0) === text.charAt(0).toUpperCase() &&
        text.endsWith('.')
      ) {
        return `t('pages.yourPage.${camelCaseKey}') or t('messages.${camelCaseKey}')`;
      }

      // Check if it contains action words
      const actionWords = [
        'click',
        'tap',
        'press',
        'select',
        'choose',
        'enter',
        'type',
        'fill',
      ];
      if (actionWords.some(action => normalized.includes(action))) {
        return `t('actions.${camelCaseKey}') or t('common.${camelCaseKey}')`;
      }

      // Default multi-word suggestion
      return `t('common.${camelCaseKey}') or t('pages.yourPage.${camelCaseKey}')`;
    }

    return `t('common.yourKey')`;
  }

  /**
   * Generate the final report
   */
  generateReport() {
    const hasViolations = this.violations.length > 0;

    console.log('📊 I18n Compliance Scan Results');
    console.log('================================\n');

    console.log(`📁 JSX/TSX files scanned: ${this.scannedFiles}`);
    console.log(`📄 Total lines: ${this.totalLines}`);
    console.log(`❌ Hardcoded labels found: ${this.violations.length}\n`);

    if (hasViolations) {
      console.log('🚨 HARDCODED LABELS FOUND:\n');

      // Group violations by file
      const violationsByFile = this.violations.reduce((acc, violation) => {
        if (!acc[violation.file]) {
          acc[violation.file] = [];
        }
        acc[violation.file].push(violation);
        return acc;
      }, {});

      Object.entries(violationsByFile).forEach(([file, violations]) => {
        console.log(`📄 ${file}:`);
        violations.forEach(violation => {
          console.log(`   Line ${violation.line}: "${violation.text}"`);
          console.log(
            `   Type: ${violation.type}${violation.attribute ? ` (${violation.attribute} attribute)` : ''}`,
          );
          console.log(`   Code: ${violation.fullLine}`);
          console.log(`   Fix:  ${violation.suggestion}`);
          console.log('');
        });
      });

      console.log('❌ BUILD FAILED: Hardcoded labels found!');
      console.log(
        '💡 Please replace all hardcoded strings with t() function calls.',
      );
      console.log(
        '📖 All user-visible text should use the translation system.\n',
      );

      return { success: false, violations: this.violations };
    } else {
      console.log('✅ No hardcoded labels found! All text uses t() pattern.');
      console.log('🎉 Build can proceed.\n');

      return { success: true, violations: [] };
    }
  }
}

// Main execution
async function main() {
  const scanner = new I18nComplianceScanner();
  const result = await scanner.scan();

  // Exit with error code if violations found
  process.exit(result.success ? 0 : 1);
}

// Run if called directly
main().catch(error => {
  console.error('Scanner failed:', error);
  process.exit(1);
});

export { I18nComplianceScanner };
