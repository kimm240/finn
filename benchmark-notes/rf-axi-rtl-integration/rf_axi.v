`timescale 1ns/1ps
module rf_axi(
 (* X_INTERFACE_INFO = "xilinx.com:signal:clock:1.0 s_axi_aclk CLK", X_INTERFACE_PARAMETER = "XIL_INTERFACENAME s_axi_aclk, ASSOCIATED_BUSIF s_axi, ASSOCIATED_RESET s_axi_aresetn, FREQ_HZ 25000000" *) input wire s_axi_aclk,
 (* X_INTERFACE_INFO = "xilinx.com:signal:reset:1.0 s_axi_aresetn RST", X_INTERFACE_PARAMETER = "XIL_INTERFACENAME s_axi_aresetn, POLARITY ACTIVE_LOW" *) input wire s_axi_aresetn,
 input wire [11:0] s_axi_awaddr, input wire s_axi_awvalid, output wire s_axi_awready,
 input wire [31:0] s_axi_wdata, input wire [3:0] s_axi_wstrb, input wire s_axi_wvalid, output wire s_axi_wready,
 output reg [1:0] s_axi_bresp, output reg s_axi_bvalid, input wire s_axi_bready,
 input wire [11:0] s_axi_araddr, input wire s_axi_arvalid, output wire s_axi_arready,
 output reg [31:0] s_axi_rdata, output reg [1:0] s_axi_rresp, output reg s_axi_rvalid, input wire s_axi_rready
);
 reg aw_pending, w_pending;
 reg [11:0] aw_addr;
 reg [31:0] w_data;
 reg [3:0] w_strb;
 reg in_we, start, running, seen_low, completed;
 reg [7:0] in_addr, in_data;
 reg [31:0] cycles;
 wire core_done;
 wire signed [31:0] core_output;
 wire [3:0] out_addr = (s_axi_araddr - 12'h800) >> 2;
 assign s_axi_awready = !aw_pending && !s_axi_bvalid;
 assign s_axi_wready = !w_pending && !s_axi_bvalid;
 assign s_axi_arready = !s_axi_rvalid;
 rf_integer8_rtl core(.clk(s_axi_aclk), .rst(!s_axi_aresetn), .in_we(in_we),
   .start(start), .in_addr(in_addr), .in_data(in_data), .done(core_done),
   .out_addr(out_addr), .out_data(core_output));
 always @(posedge s_axi_aclk) begin
  if (!s_axi_aresetn) begin
   aw_pending<=0; w_pending<=0; s_axi_bvalid<=0; s_axi_bresp<=0;
   s_axi_rvalid<=0; s_axi_rresp<=0; s_axi_rdata<=0;
   in_we<=0; start<=0; running<=0; seen_low<=0; completed<=0; cycles<=0;
   in_addr<=0; in_data<=0; aw_addr<=0; w_data<=0; w_strb<=0;
  end else begin
   in_we<=0; start<=0;
   if (s_axi_awready && s_axi_awvalid) begin aw_pending<=1; aw_addr<=s_axi_awaddr; end
   if (s_axi_wready && s_axi_wvalid) begin w_pending<=1; w_data<=s_axi_wdata; w_strb<=s_axi_wstrb; end
   if (s_axi_bvalid && s_axi_bready) s_axi_bvalid<=0;
   if (aw_pending && w_pending && !s_axi_bvalid) begin
    aw_pending<=0; w_pending<=0; s_axi_bvalid<=1; s_axi_bresp<=0;
    if (aw_addr==12'h000) begin
     if (w_strb[0] && w_data[0]) begin
      if (running) s_axi_bresp<=2'b10;
      else begin start<=1; running<=1; seen_low<=0; completed<=0; cycles<=0; end
     end
    end else if (aw_addr>=12'h400 && aw_addr<12'h800 && aw_addr[1:0]==0) begin
     if (running) s_axi_bresp<=2'b10;
     else if (w_strb[0]) begin in_we<=1; in_addr<=(aw_addr-12'h400)>>2; in_data<=w_data[7:0]; end
    end else s_axi_bresp<=2'b10;
   end
   if (running) begin
    cycles<=cycles+1;
    if (!core_done) seen_low<=1;
    if (seen_low && core_done) begin running<=0; completed<=1; end
   end
   if (s_axi_rvalid && s_axi_rready) s_axi_rvalid<=0;
   if (s_axi_arready && s_axi_arvalid) begin
    s_axi_rvalid<=1; s_axi_rresp<=0; s_axi_rdata<=0;
    if (s_axi_araddr==12'h000) s_axi_rdata<={30'b0,running,completed};
    else if (s_axi_araddr==12'h004) s_axi_rdata<=cycles;
    else if (s_axi_araddr>=12'h800 && s_axi_araddr<12'h82c && s_axi_araddr[1:0]==0) s_axi_rdata<=core_output;
    else s_axi_rresp<=2'b10;
   end
  end
 end
endmodule
