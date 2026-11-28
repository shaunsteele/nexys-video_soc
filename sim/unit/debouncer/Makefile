# tb_debouncer makefile

SIM ?= verilator
TOPLEVEL_LANG = verilog
TOPLEVEL = debouncer
COCOTB_TEST_MODULES = tb_debouncer

VERILOG_SOURCES := $(abspath ../../../hw/rtl/basic_io/debouncer.sv)
# SIM_BUILD := $(abspath ../../../sim_build/debouncer)

DATA_WIDTH ?= 1
CNTR_WIDTH ?= 3

COMPILE_ARGS += -GDATA_WIDTH=$(DATA_WIDTH) -GCNTR_WIDTH=$(CNTR_WIDTH)
COMPILE_ARGS += --timing

EXTRA_ARGS += --trace --trace-structs --coverage

include $(shell cocotb-config --makefiles)/Makefile.sim

.PHONY: coverage
coverage: sim
	verilator_coverage --report summary --annotate-min 1 coverage.dat

clean::
	$(RM) -r -f __pycache__ coverage_annotated
	$(RM) -f coverage.dat
