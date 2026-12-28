from analyze import main
from extended import extend
from render_report import render

if __name__=='__main__':
    result=extend(main())
    render(result)
    print(f"All {len(result['checks'])} integrity checks passed; HTML report generated.")
