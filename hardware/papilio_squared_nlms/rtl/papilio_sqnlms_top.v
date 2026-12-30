// =============================================================================
// papilio_sqnlms_top.v - UART replay wrapper for sqnlms_core on the Papilio Pro
// (Spartan-6 XC6SLX9-2TQG144, 32 MHz oscillator, FTDI USB-UART).
// UART modules (uart_rx.v / uart_tx.v), power-on reset idiom and pin constraints are
// reused unchanged from H. S. Mazumdar, SENA-stochastic-FPGA-learning @ dae8933,
// papilio_calibration_C1 (MIT licence).
//
// Protocol 115200 8N1, multi-byte fields little-endian, data words 4 bytes two's
// complement (sign-extended from WD bits):
//   'V'                      -> A6 01 ALGO_ID WD F                     (5 bytes)
//   'W' a0 a1 d0 d1 d2 d3    -> 'w'            write register a (0..511)
//   'R' a0 a1                -> d0 d1 d2 d3    read register a
//   'S' + 17 words (x0..x15, y)  -> 'D' yhat[4] cycles[4]
//        x,y are written to registers 0..16, the core runs one predict+update;
//        yhat is the prediction made BEFORE the update; cycles counts only core
//        compute clocks (start..done), UART time is excluded.
//   'L' n0 n1 n2 n3          -> 'L' total_cycles[4]   run the core n times back-to-back on the
//        current registers (no UART traffic) - for measuring active supply power.
// =============================================================================
`timescale 1ns/1ps

module papilio_sqnlms_top #(
    parameter integer CLKS_PER_BIT = 278,
    parameter integer WD = 32,
    parameter integer F  = 24,
    parameter integer FR = 30,
    parameter integer ALGO_ID = 1,
    parameter PROG_FILE = "prog_sq_wd32.mem"
) (
    input  wire clk,
    input  wire rx,
    output wire tx,
    output wire led
);
    reg [7:0] por = 8'd0;
    wire rst_n = por[7];
    always @(posedge clk)
        if (!por[7]) por <= por + 8'd1;

    wire [7:0] rx_data; wire rx_valid;
    reg  [7:0] tx_data; reg tx_send; wire tx_busy;
    uart_rx #(.CLKS_PER_BIT(CLKS_PER_BIT)) u_rx (.clk(clk), .rst_n(rst_n), .rx(rx), .data(rx_data), .valid(rx_valid));
    uart_tx #(.CLKS_PER_BIT(CLKS_PER_BIT)) u_tx (.clk(clk), .rst_n(rst_n), .data(tx_data), .send(tx_send), .tx(tx), .busy(tx_busy));

    reg          core_start, ext_we;
    reg  [8:0]   ext_addr;
    reg  [WD-1:0] ext_wdata;
    wire [WD-1:0] ext_rdata;
    wire         core_busy, core_done;
    wire [31:0]  core_cycles;
    sqnlms_core #(.WD(WD), .F(F), .FR(FR), .PROG_FILE(PROG_FILE)) u_core (
        .clk(clk), .rst_n(rst_n), .start(core_start), .busy(core_busy), .done(core_done),
        .cycles(core_cycles), .ext_we(ext_we), .ext_addr(ext_addr), .ext_wdata(ext_wdata), .ext_rdata(ext_rdata));

    wire signed [WD-1:0] rds = ext_rdata;
    wire signed [31:0]   rsx = rds;

    localparam [3:0] C_IDLE = 4'd0, C_A = 4'd1, C_WD = 4'd2, C_SD = 4'd3, C_RUNS = 4'd4, C_RUN = 4'd5,
                     C_RD1 = 4'd6, C_RD2 = 4'd7, C_RD3 = 4'd8, C_TX = 4'd9, C_TXW1 = 4'd10, C_TXW2 = 4'd11,
                     C_LC = 4'd12, C_LOOP = 4'd13, C_LS = 4'd14, C_LW = 4'd15;
    reg [31:0] lcount, ltot;
    reg [3:0]  cs;
    reg [7:0]  cmd;
    reg [6:0]  bc;
    reg [31:0] sh;
    reg [8:0]  addr, widx;
    reg [31:0] cyc_lat;
    reg [7:0]  txb0, txb1, txb2, txb3, txb4, txb5, txb6, txb7, txb8;
    reg [3:0]  tlen, tidx;
    wire [31:0] shn = {rx_data, sh[31:8]};
    reg [7:0]  tcur;
    always @* begin
        case (tidx)
            4'd0: tcur = txb0; 4'd1: tcur = txb1; 4'd2: tcur = txb2; 4'd3: tcur = txb3;
            4'd4: tcur = txb4; 4'd5: tcur = txb5; 4'd6: tcur = txb6; 4'd7: tcur = txb7;
            default: tcur = txb8;
        endcase
    end

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            cs <= C_IDLE; cmd <= 8'd0; bc <= 7'd0; sh <= 32'd0; addr <= 9'd0; widx <= 9'd0;
            cyc_lat <= 32'd0; lcount <= 32'd0; ltot <= 32'd0; tlen <= 4'd0; tidx <= 4'd0; tx_data <= 8'd0; tx_send <= 1'b0;
            core_start <= 1'b0; ext_we <= 1'b0; ext_addr <= 9'd0; ext_wdata <= {WD{1'b0}};
            txb0 <= 0; txb1 <= 0; txb2 <= 0; txb3 <= 0; txb4 <= 0; txb5 <= 0; txb6 <= 0; txb7 <= 0; txb8 <= 0;
        end else begin
            tx_send <= 1'b0; ext_we <= 1'b0; core_start <= 1'b0;
            case (cs)
                C_IDLE: if (rx_valid) begin
                    cmd <= rx_data; bc <= 7'd0;
                    if (rx_data == 8'h56) begin           // 'V'
                        txb0 <= 8'hA6; txb1 <= 8'h01; txb2 <= ALGO_ID; txb3 <= WD; txb4 <= F;
                        tlen <= 4'd5; tidx <= 4'd0; cs <= C_TX;
                    end else if (rx_data == 8'h57 || rx_data == 8'h52)   // 'W' 'R'
                        cs <= C_A;
                    else if (rx_data == 8'h4C) begin      // 'L'
                        ltot <= 32'd0; cs <= C_LC;
                    end
                    else if (rx_data == 8'h53) begin      // 'S'
                        widx <= 9'd0; cs <= C_SD;
                    end
                end
                C_A: if (rx_valid) begin
                    if (bc == 7'd0) begin addr[7:0] <= rx_data; bc <= 7'd1; end
                    else begin
                        addr[8] <= rx_data[0]; bc <= 7'd0;
                        cs <= (cmd == 8'h57) ? C_WD : C_RD1;
                    end
                end
                C_WD: if (rx_valid) begin
                    sh <= shn;
                    if (bc == 7'd3) begin
                        ext_we <= 1'b1; ext_addr <= addr; ext_wdata <= shn[WD-1:0];
                        txb0 <= 8'h77; tlen <= 4'd1; tidx <= 4'd0; cs <= C_TX;
                    end else bc <= bc + 7'd1;
                end
                C_SD: if (rx_valid) begin
                    sh <= shn; bc <= bc + 7'd1;
                    if (bc[1:0] == 2'd3) begin
                        ext_we <= 1'b1; ext_addr <= widx; ext_wdata <= shn[WD-1:0];
                        widx <= widx + 9'd1;
                        if (widx == 9'd16) cs <= C_RUNS;
                    end
                end
                C_LC: if (rx_valid) begin
                    sh <= shn;
                    if (bc == 7'd3) begin lcount <= shn; cs <= C_LOOP; end
                    else bc <= bc + 7'd1;
                end
                C_LOOP: if (lcount == 32'd0) begin
                    txb0 <= 8'h4C; txb1 <= ltot[7:0]; txb2 <= ltot[15:8]; txb3 <= ltot[23:16]; txb4 <= ltot[31:24];
                    tlen <= 4'd5; tidx <= 4'd0; cs <= C_TX;
                end else cs <= C_LS;
                C_LS: begin core_start <= 1'b1; cs <= C_LW; end
                C_LW: if (core_done) begin ltot <= ltot + core_cycles; lcount <= lcount - 32'd1; cs <= C_LOOP; end
                C_RUNS: begin core_start <= 1'b1; cs <= C_RUN; end
                C_RUN: if (core_done) begin cyc_lat <= core_cycles; addr <= 9'd20; cs <= C_RD1; end
                C_RD1: begin ext_addr <= addr; cs <= C_RD2; end
                C_RD2: cs <= C_RD3;
                C_RD3: begin
                    tidx <= 4'd0; cs <= C_TX;
                    if (cmd == 8'h53) begin
                        txb0 <= 8'h44; txb1 <= rsx[7:0]; txb2 <= rsx[15:8]; txb3 <= rsx[23:16]; txb4 <= rsx[31:24];
                        txb5 <= cyc_lat[7:0]; txb6 <= cyc_lat[15:8]; txb7 <= cyc_lat[23:16]; txb8 <= cyc_lat[31:24];
                        tlen <= 4'd9;
                    end else begin
                        txb0 <= rsx[7:0]; txb1 <= rsx[15:8]; txb2 <= rsx[23:16]; txb3 <= rsx[31:24];
                        tlen <= 4'd4;
                    end
                end
                C_TX: if (!tx_busy) begin tx_data <= tcur; tx_send <= 1'b1; cs <= C_TXW1; end
                C_TXW1: if (tx_busy) cs <= C_TXW2;
                C_TXW2: if (!tx_busy) begin
                    if (tidx == tlen - 4'd1) cs <= C_IDLE;
                    else begin tidx <= tidx + 4'd1; cs <= C_TX; end
                end
                default: cs <= C_IDLE;
            endcase
        end
    end

    reg [24:0] hb = 25'd0;
    always @(posedge clk) hb <= hb + 25'd1;
    assign led = hb[24] ^ core_busy;
endmodule
