# tb_debouncer.py

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

SYNC_DELAY = 2
CNTR_WIDTH = 1
DEBOUNCE_CYCLES = 1


def set_debounce_cycles(cntr_width):
    global DEBOUNCE_CYCLES
    DEBOUNCE_CYCLES = (2 ** cntr_width) + SYNC_DELAY + 1


async def cycles(dut, count):
    for _ in range(count):
        await RisingEdge(dut.clk)
    await Timer(1, unit="ns")


async def start_clock(dut):
    dut.clk.value = 0
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())


@cocotb.test()
async def test_initial_reset(dut):
    await start_clock(dut)
    dut.rst_n.value = 0
    dut.i_async.value = 0

    await cycles(dut, 3)
    dut.rst_n.value = 1
    await cycles(dut, 3)
    assert int(dut.o_data.value) == 0


@cocotb.test()
async def test_stable(dut):
    await start_clock(dut)
    set_debounce_cycles(int(dut.CNTR_WIDTH.value))

    dut.i_async.value = 1
    await cycles(dut, DEBOUNCE_CYCLES)
    assert int(dut.o_data.value) == 1

    dut.i_async.value = 0
    await cycles(dut, DEBOUNCE_CYCLES)
    assert int(dut.o_data.value) == 0


@cocotb.test()
async def test_pulse(dut):
    await start_clock(dut)
    set_debounce_cycles(int(dut.CNTR_WIDTH.value))

    dut.i_async.value = 1
    await cycles(dut, 1)
    dut.i_async.value = 0
    await cycles(dut, DEBOUNCE_CYCLES)
    assert int(dut.o_data.value) == 0


@cocotb.test()
async def test_counter_boundary(dut):
    await start_clock(dut)
    set_debounce_cycles(int(dut.CNTR_WIDTH.value))

    dut.i_async.value = 1
    await cycles(dut, DEBOUNCE_CYCLES - 1)
    assert int(dut.o_data.value) == 0
    await cycles(dut, 1)
    assert int(dut.o_data.value) == 1

    dut.i_async.value = 0
    await cycles(dut, DEBOUNCE_CYCLES - 1)
    assert int(dut.o_data.value) == 1
    await cycles(dut, 1)
    assert int(dut.o_data.value) == 0


@cocotb.test()
async def test_counter_bounce(dut):
    await start_clock(dut)
    set_debounce_cycles(int(dut.CNTR_WIDTH.value))

    dut.i_async.value = 1
    await cycles(dut, DEBOUNCE_CYCLES - 3)
    dut.i_async.value = 0
    assert int(dut.o_data.value) == 0
    await cycles(dut, 1)
    dut.i_async.value = 1
    await cycles(dut, 1)
    assert int(dut.o_data.value) == 0
    await cycles(dut, DEBOUNCE_CYCLES - 1)
    assert int(dut.o_data.value) == 1


@cocotb.test()
async def test_in_progress_reset(dut):
    await start_clock(dut)
    set_debounce_cycles(int(dut.CNTR_WIDTH.value))

    dut.i_async.value = 0
    await cycles(dut, DEBOUNCE_CYCLES - 3)
    assert int(dut.o_data.value) == 1
    dut.rst_n.value = 0
    await cycles(dut, 1)
    assert int(dut.o_data.value) == 1
    dut.rst_n.value = 1
    await cycles(dut, DEBOUNCE_CYCLES - 1)
    assert int(dut.o_data.value) == 0
