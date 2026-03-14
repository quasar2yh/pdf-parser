import sys
from pathlib import Path
from pypdf import PdfReader, PdfWriter


def extract_pages(pdf_path: str, page_range: str, output_dir: str = None):
    """
    PDF 파일에서 특정 페이지 범위를 추출하여 하나의 PDF 파일로 저장합니다.

    Args:
        pdf_path: PDF 파일 경로
        page_range: 페이지 범위 (예: "1-3" 또는 "1,3,5" 또는 "1")
        output_dir: 출력 디렉토리 (None이면 PDF 파일이 있는 디렉토리의 하위)
    """
    try:
        # 입력 파일 확인
        pdf_file = Path(pdf_path)
        if not pdf_file.exists():
            print(f"오류: 파일을 찾을 수 없습니다 - {pdf_path}")
            return False

        # 출력 디렉토리 결정
        if output_dir is None:
            # PDF 파일이 있는 디렉토리의 하위에 파일명으로 디렉토리 생성
            base_name = pdf_file.stem
            output_path = pdf_file.parent / base_name
        else:
            output_path = Path(output_dir)

        # 출력 디렉토리 생성
        output_path.mkdir(parents=True, exist_ok=True)

        # PDF 파일 열기
        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)
        print(f"PDF 파일 로드됨: {pdf_file.name} ({total_pages}페이지)")

        # 페이지 범위 파싱
        pages_to_extract = parse_page_range(page_range, total_pages)

        if not pages_to_extract:
            print("오류: 유효한 페이지가 없습니다")
            return False

        # 파일명 (확장자 제외)
        base_name = pdf_file.stem

        # 페이지 범위를 파일명으로 변환
        output_filename = format_output_filename(base_name, pages_to_extract)

        # PDF 작성기 생성 및 페이지 추가
        writer = PdfWriter()
        for page_num in pages_to_extract:
            writer.add_page(reader.pages[page_num - 1])  # 0-indexed

        # 출력 파일명으로 저장
        output_file = output_path / f"{output_filename}.pdf"

        with open(output_file, "wb") as f:
            writer.write(f)

        print(f"✓ 저장됨: {output_file.name}")
        print(f"경로: {output_file}")
        print(f"포함된 페이지: {', '.join(map(str, pages_to_extract))}")
        print(f"총 {len(pages_to_extract)}개 페이지")

        return True

    except Exception as e:
        print(f"오류 발생: {e}")
        return False


def format_output_filename(base_name: str, pages: list[int]) -> str:
    """
    페이지 목록을 기반으로 출력 파일명을 생성합니다.

    예시:
    - [1, 2, 3] → "파일명_001-003"
    - [1, 3, 5] → "파일명_001_003_005"
    - [1, 2, 3, 5, 6, 7] → "파일명_001-003_005-007"
    """
    if not pages:
        return base_name

    # 연속된 페이지 범위 찾기
    ranges = []
    start = pages[0]
    end = pages[0]

    for i in range(1, len(pages)):
        if pages[i] == end + 1:
            # 범위 계속
            end = pages[i]
        else:
            # 범위 종료
            if start == end:
                ranges.append(f"{start:03d}")
            else:
                ranges.append(f"{start:03d}-{end:03d}")
            start = pages[i]
            end = pages[i]

    # 마지막 범위 추가
    if start == end:
        ranges.append(f"{start:03d}")
    else:
        ranges.append(f"{start:03d}-{end:03d}")

    return f"{base_name}_{'_'.join(ranges)}"


def parse_page_range(page_range: str, total_pages: int) -> list[int]:
    """
    페이지 범위 문자열을 정수 리스트로 변환합니다.

    지원 형식:
    - "1-3" → [1, 2, 3]
    - "1,3,5" → [1, 3, 5]
    - "1-3,5" → [1, 2, 3, 5]
    - "1" → [1]
    """
    pages = []

    try:
        parts = page_range.split(",")

        for part in parts:
            part = part.strip()

            if "-" in part:
                # 범위 처리
                start_str, end_str = part.split("-", 1)
                start = int(start_str.strip())
                end = int(end_str.strip())

                if start > end:
                    start, end = end, start

                # 범위 검증
                start = max(1, min(start, total_pages))
                end = max(1, min(end, total_pages))

                pages.extend(range(start, end + 1))
            else:
                # 단일 페이지
                page_num = int(part.strip())
                if 1 <= page_num <= total_pages:
                    pages.append(page_num)

        # 중복 제거 및 정렬
        pages = sorted(set(pages))
        return pages

    except ValueError:
        print("오류: 유효한 페이지 범위를 입력하세요")
        return []


def print_help():
    """상세한 도움말 출력"""
    help_text = """
╔═══════════════════════════════════════════════════════════════════════════╗
║                    PDF PARSER - 페이지 범위 추출 도구                      ║
╚═══════════════════════════════════════════════════════════════════════════╝

📋 설명:
  PDF 파일에서 지정한 페이지 범위를 추출하여 개별 PDF 파일로 저장합니다.
  각 페이지는 "파일명_페이지번호.pdf" 형식으로 저장됩니다.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 기본 사용법:
  python main.py <PDF파일> <페이지범위> [출력디렉토리]

📥 인수 설명:
  <PDF파일>          : 처리할 PDF 파일 경로 (필수)
  <페이지범위>       : 추출할 페이지 범위 (필수)
  [출력디렉토리]     : 결과 저장 디렉토리 (선택, 미지정 시 PDF 파일 위치에 자동 생성)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📝 페이지 범위 형식:

  1. 연속 범위: "1-5"
     → 1페이지부터 5페이지까지 추출

  2. 개별 페이지: "1,3,5"
     → 1, 3, 5페이지만 추출

  3. 혼합 형식: "1-3,5,7-9"
     → 1-3페이지, 5페이지, 7-9페이지 추출

  4. 단일 페이지: "5"
     → 5페이지만 추출

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

💡 사용 예시:

  1. 기본 사용 (PDF 파일 위치의 하위 디렉토리에 자동 생성)
     $ python main.py ./docs/document.pdf 1-3
     → ./docs/document/ 디렉토리 생성 후 저장

  2. 개별 페이지 추출
     $ python main.py ./docs/document.pdf 1,3,5
     → ./docs/document/document_001_003_005.pdf

  3. 혼합 형식 사용
     $ python main.py ./docs/document.pdf 1-3,5,10-12
     → ./docs/document/document_001-003_005_010-012.pdf

  4. 다른 디렉토리에 저장
     $ python main.py ./docs/document.pdf 1-5 ./my_output
     → ./my_output/document_001-005.pdf

  5. 절대 경로 사용
     $ python main.py C:\\docs\\report.pdf 1-10
     → C:\\docs\\report\\report_001-010.pdf

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚙️  저장 구조 및 파일명 규칙:

  원본 파일 위치: /path/to/document.pdf
  저장 디렉토리: /path/to/document/ (자동 생성)

  페이지 1-3 추출 시: document_001-003.pdf
  페이지 1,3,5 추출 시: document_001_003_005.pdf

  → 페이지 번호는 3자리 숫자로 표시됩니다 (001, 002, ..., 999)
  → 연속 범위는 하이픈(-), 개별 페이지는 언더스코어(_)로 구분됩니다

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️  주의사항:

  • 페이지 번호는 1부터 시작합니다 (0이 아님)
  • 존재하지 않는 페이지는 자동으로 무시됩니다
  • 범위가 뒤집혀있어도 자동으로 정렬됩니다 (예: "5-1" → "1-5")
  • 중복된 페이지는 한 번만 추출됩니다

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🆘 도움말 보기:

  $ python main.py help
  $ python main.py --help
  $ python main.py -h

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    print(help_text)


def main():
    # 도움말 요청 확인
    if len(sys.argv) > 1 and sys.argv[1] in ("help", "--help", "-h"):
        print_help()
        sys.exit(0)

    if len(sys.argv) < 3:
        print("사용법: python main.py <PDF파일> <페이지범위> [출력디렉토리]")
        print("\n기본 동작: PDF 파일이 있는 디렉토리의 하위에 파일명으로 디렉토리 생성 후 저장")
        print("예: python main.py ./docs/report.pdf 1-5")
        print("    → ./docs/report/ 디렉토리에 report_001-005.pdf 저장")
        print("\n도움말: python main.py help")
        sys.exit(1)

    pdf_file = sys.argv[1]
    page_range = sys.argv[2]
    output_dir = sys.argv[3] if len(sys.argv) > 3 else "./output"

    extract_pages(pdf_file, page_range, output_dir)


if __name__ == "__main__":
    main()
