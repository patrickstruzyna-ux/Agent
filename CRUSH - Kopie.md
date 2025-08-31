Panic in main: runtime error: slice bounds out of range [138:0]

Time: 2025-08-06T02:07:26+02:00

Stack Trace:
goroutine 1 [running]:
runtime/debug.Stack()
	/opt/hostedtoolcache/go/1.24.5/x64/src/runtime/debug/stack.go:26 +0x5e
github.com/charmbracelet/crush/internal/log.RecoverPanic({0x204c6ae, 0x4}, 0x24467a0)
	/home/runner/work/crush/crush/internal/log/log.go:62 +0x238
panic({0x1f061e0?, 0xc000b14300?})
	/opt/hostedtoolcache/go/1.24.5/x64/src/runtime/panic.go:792 +0x132
github.com/charmbracelet/crush/internal/app.(*App).RunNonInteractive(0xc000359c00, {0x270fcc8, 0xc000063240}, {0xc000150000, 0xc0}, 0x0)
	/home/runner/work/crush/crush/internal/app/app.go:186 +0xeae
github.com/charmbracelet/crush/internal/cmd.init.func3(0x36cae80, {0xc00028f120, 0x1, 0x1})
	/home/runner/work/crush/crush/internal/cmd/run.go:52 +0x26e
github.com/spf13/cobra.(*Command).execute(0x36cae80, {0xc00028f070, 0x1, 0x1})
	/home/runner/go/pkg/mod/github.com/spf13/cobra@v1.9.1/command.go:1015 +0xaaa
github.com/spf13/cobra.(*Command).ExecuteC(0x36cabc0)
	/home/runner/go/pkg/mod/github.com/spf13/cobra@v1.9.1/command.go:1148 +0x46f
github.com/spf13/cobra.(*Command).Execute(...)
	/home/runner/go/pkg/mod/github.com/spf13/cobra@v1.9.1/command.go:1071
github.com/spf13/cobra.(*Command).ExecuteContext(...)
	/home/runner/go/pkg/mod/github.com/spf13/cobra@v1.9.1/command.go:1064
github.com/charmbracelet/fang.Execute({0x270f420, 0x375dc80}, 0x36cabc0, {0xc00053fed0, 0x2, 0xd?})
	/home/runner/go/pkg/mod/github.com/charmbracelet/fang@v0.3.1-0.20250711140230-d5ebb8c1d674/fang.go:169 +0x372
github.com/charmbracelet/crush/internal/cmd.Execute()
	/home/runner/work/crush/crush/internal/cmd/root.go:83 +0xd3
main.main()
	/home/runner/work/crush/crush/main.go:30 +0x6c

