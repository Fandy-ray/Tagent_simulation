export type CourseSuggestion = { id: string; title: [string, string]; content: string };

export function coursePrompts(name: string, material = '') {
	const course = name.trim() || '当前课程';
	let description = `围绕「${course}」的概念、案例和练习提问。`;
	let questions = [
		`学习「${course}」应该先理解哪些概念？它们之间有什么联系？`,
		`请用一个具体案例解释「${course}」中的一个核心概念。`,
		`请围绕「${course}」出三道由浅入深的练习题，让我先尝试作答。`
	];
	if (/系统建模与仿真/.test(course)) {
		description = '从建模假设、参数选择到结果验证，讨论怎样用仿真解释真实系统。';
		questions = ['离散事件仿真中的实体、事件和资源有什么区别？', '怎样用排队模型估计增加一个服务窗口后的平均等待时间？', '如何判断仿真结果与实际系统的差异是否可以接受？'];
	} else if (/^(航空航天|航天)探索实验室$/.test(course)) {
		description = '从火箭发射到卫星运行，探索航天现象背后的原理。';
		questions = ['火箭为什么能在真空中加速？', '卫星进入更高的圆轨道后，速度和周期会怎样变化？', '请用三道题考考我对火箭推力、重力和轨道运动的理解。'];
	}
	if (material) questions[1] = `学习「${course}」时，怎样用一个例子解释《${material}》中的核心概念？`;
	const labels = ['理解概念', '分析案例', '检验理解'];
	const suggestions: CourseSuggestion[] = questions.map((content, index) => ({
		id: 'course-' + index, title: [labels[index], content], content
	}));
	return { description, suggestions };
}
